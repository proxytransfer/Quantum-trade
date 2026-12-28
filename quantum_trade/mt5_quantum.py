"""M5 quantum-classifier runner with optional MetaTrader 5 order execution.

Default mode is signal-only. Pass --live explicitly to submit orders to the
connected MT5 terminal. The model uses a Qiskit 3-qubit variational circuit.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd

from .quantum_classifier import QuantumM5Model, latest_features, train_quantum_model


def _load_mt5():
    try:
        import MetaTrader5 as mt5
    except ImportError as exc:
        raise RuntimeError("Install the Windows MT5 extra: pip install -e '.[mt5]'") from exc
    if not mt5.initialize():
        raise RuntimeError(f"MT5 initialize failed: {mt5.last_error()}")
    return mt5


def _rates_frame(mt5, symbol: str, count: int) -> pd.DataFrame:
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_M5, 1, count)
    if rates is None or len(rates) < 100:
        raise RuntimeError(f"Could not retrieve enough closed M5 candles: {mt5.last_error()}")
    frame = pd.DataFrame(rates)
    frame["timestamp"] = pd.to_datetime(frame["time"], unit="s", utc=True)
    return frame[["timestamp", "open", "high", "low", "close", "tick_volume"]].rename(
        columns={"tick_volume": "volume"}
    )


def _volume_for_risk(mt5, symbol: str, entry: float, stop: float,
                     risk_fraction: float) -> float:
    info = mt5.symbol_info(symbol)
    account = mt5.account_info()
    if info is None or account is None or info.trade_tick_size <= 0 or info.trade_tick_value <= 0:
        raise RuntimeError("MT5 symbol/account does not expose valid tick value information")
    risk_cash = float(account.equity) * risk_fraction
    loss_one_lot = abs(entry - stop) / info.trade_tick_size * info.trade_tick_value
    if loss_one_lot <= 0:
        raise RuntimeError("Invalid stop distance or tick value")
    raw = risk_cash / loss_one_lot
    step = info.volume_step
    volume = np.floor(raw / step) * step
    volume = min(float(info.volume_max), float(volume))
    if volume < float(info.volume_min):
        raise RuntimeError("Calculated volume is below broker minimum; trade skipped")
    return float(round(volume, 8))


def _submit_trade(mt5, symbol: str, side: str, atr: float, risk_fraction: float,
                  reward_risk: float, magic: int, live: bool) -> dict:
    info = mt5.symbol_info(symbol)
    tick = mt5.symbol_info_tick(symbol)
    if info is None or tick is None:
        raise RuntimeError(f"Symbol unavailable: {symbol}")
    if not info.visible and not mt5.symbol_select(symbol, True):
        raise RuntimeError(f"Could not select symbol {symbol}")
    positions = mt5.positions_get(symbol=symbol)
    if positions:
        return {"status": "SKIP", "reason": "position_already_open", "count": len(positions)}

    point = float(info.point)
    spread_points = (float(tick.ask) - float(tick.bid)) / point
    if spread_points > 100:
        return {"status": "SKIP", "reason": "spread_over_100_points",
                "spread_points": spread_points}

    buy = side == "BUY"
    order_type = mt5.ORDER_TYPE_BUY if buy else mt5.ORDER_TYPE_SELL
    entry = float(tick.ask if buy else tick.bid)
    distance = max(1.5 * atr, 10.0 * point)
    stop = entry - distance if buy else entry + distance
    target = entry + reward_risk * distance if buy else entry - reward_risk * distance
    volume = _volume_for_risk(mt5, symbol, entry, stop, risk_fraction)
    # SYMBOL_FILLING_* flags and ORDER_FILLING_* enum values are different.
    if info.filling_mode & 2:
        filling = mt5.ORDER_FILLING_IOC
    elif info.filling_mode & 1:
        filling = mt5.ORDER_FILLING_FOK
    else:
        filling = mt5.ORDER_FILLING_RETURN
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": order_type,
        "price": entry,
        "sl": round(stop, info.digits),
        "tp": round(target, info.digits),
        "deviation": 30,
        "magic": magic,
        "comment": "QuantumM5-VQC",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": filling,
    }
    check = mt5.order_check(request)
    if check is None or check.retcode != 0:
        return {"status": "REJECTED_BY_CHECK", "check": str(check), "request": request}
    if not live:
        return {"status": "DRY_RUN", "request": request}
    result = mt5.order_send(request)
    if result is None:
        return {"status": "SEND_FAILED", "error": str(mt5.last_error())}
    accepted = result.retcode in (mt5.TRADE_RETCODE_DONE, mt5.TRADE_RETCODE_PLACED)
    return {"status": "SENT" if accepted else "BROKER_REJECTED",
            "retcode": result.retcode, "comment": result.comment,
            "order": result.order, "deal": result.deal}


def run(symbol: str, live: bool, risk_fraction: float, threshold: float,
        model_path: Path, bars: int, retrain: bool) -> None:
    mt5 = _load_mt5()
    try:
        if not mt5.symbol_select(symbol, True):
            raise RuntimeError(f"Cannot select {symbol}: {mt5.last_error()}")
        history = _rates_frame(mt5, symbol, bars)
        if retrain or not model_path.exists():
            model = train_quantum_model(history)
            model.save(model_path)
            print({"model": "trained", "samples": model.trained_samples,
                   "validation_accuracy": model.validation_accuracy,
                   "validation_brier": model.validation_brier})
        else:
            model = QuantumM5Model.load(model_path)

        last_bar = None
        print({"engine": "Qiskit-VQC-3Q", "symbol": symbol, "timeframe": "M5",
               "mode": "LIVE" if live else "SIGNAL_ONLY", "threshold": threshold})
        while True:
            candles = _rates_frame(mt5, symbol, max(100, min(bars, 1000)))
            current_bar = candles["timestamp"].iloc[-1]
            if current_bar != last_bar:
                last_bar = current_bar
                probability_up = model.predict_proba(latest_features(candles))
                atr = float((candles.high - candles.low).rolling(14).mean().iloc[-1])
                if probability_up >= threshold:
                    side = "BUY"
                elif probability_up <= 1.0 - threshold:
                    side = "SELL"
                else:
                    side = "WAIT"
                report = {"bar": str(current_bar), "p_up": round(probability_up, 5),
                          "decision": side, "validation_accuracy": model.validation_accuracy,
                          "validation_brier": model.validation_brier}
                if side != "WAIT":
                    report["execution"] = _submit_trade(
                        mt5, symbol, side, atr, risk_fraction, 2.0, 6102026, live
                    )
                print(report, flush=True)
            time.sleep(2)
    finally:
        mt5.shutdown()


def main() -> None:
    parser = argparse.ArgumentParser(description="Quantum VQC M5 signal/trade runner")
    parser.add_argument("--symbol", required=True, help="Exact broker symbol, e.g. NQ or broker suffix")
    parser.add_argument("--live", action="store_true", help="Submit real orders; default is signal-only")
    parser.add_argument("--risk", type=float, default=0.0025, help="Equity risk fraction per trade")
    parser.add_argument("--threshold", type=float, default=0.60, help="BUY/SELL probability threshold")
    parser.add_argument("--bars", type=int, default=1200)
    parser.add_argument("--model", type=Path, default=Path("quantum_m5_model.json"))
    parser.add_argument("--retrain", action="store_true")
    args = parser.parse_args()
    if not 0.0001 <= args.risk <= 0.02:
        parser.error("--risk must be between 0.0001 and 0.02")
    if not 0.5 < args.threshold < 1.0:
        parser.error("--threshold must be between 0.5 and 1.0")
    run(args.symbol, args.live, args.risk, args.threshold, args.model, args.bars, args.retrain)


if __name__ == "__main__":
    main()
