"""Experimental quantum-inspired stochastic walk, simulated classically.

Combines coherent Hamiltonian evolution and classical jump channels. No quantum
hardware is used and no quantum speedup is claimed.
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import expm


def quantum_stochastic_walk(transition: np.ndarray, hamiltonian: np.ndarray | None = None,
                            coherence: float = 0.35, duration: float = 1.0,
                            initial_state: np.ndarray | None = None) -> np.ndarray:
    """Return final state probabilities for a finite-state quantum stochastic walk.

    transition[i,j] is the classical transition probability from state i to state j.
    coherence in [0,1] controls coherent versus dissipative evolution.
    """
    p = np.asarray(transition, dtype=float)
    if p.ndim != 2 or p.shape[0] != p.shape[1] or p.shape[0] < 2:
        raise ValueError("transition must be square with at least two states")
    n = p.shape[0]
    if np.any(p < 0) or not np.allclose(p.sum(axis=1), 1.0, atol=1e-8):
        raise ValueError("transition must be row-stochastic")
    if not 0 <= coherence <= 1 or duration < 0:
        raise ValueError("coherence must be in [0,1] and duration non-negative")
    h = np.asarray(hamiltonian if hamiltonian is not None else (p + p.T) / 2, dtype=complex)
    if h.shape != (n, n) or not np.allclose(h, h.conj().T, atol=1e-9):
        raise ValueError("hamiltonian must be Hermitian and match transition dimensions")

    psi = np.zeros(n, dtype=complex)
    if initial_state is None:
        psi[0] = 1.0
    else:
        psi = np.asarray(initial_state, dtype=complex)
        if psi.shape != (n,) or np.linalg.norm(psi) == 0:
            raise ValueError("initial_state must be a nonzero vector of length n")
        psi = psi / np.linalg.norm(psi)
    rho0 = np.outer(psi, psi.conj())
    ident = np.eye(n, dtype=complex)
    # Column-major vectorization: vec(A X B) = (B.T kron A) vec(X).
    coherent = -1j * (np.kron(ident, h) - np.kron(h.T, ident))
    dissipator = np.zeros((n * n, n * n), dtype=complex)
    for i in range(n):
        for j in range(n):
            rate = p[i, j] if i != j else 0.0
            if rate <= 0:
                continue
            jump = np.zeros((n, n), dtype=complex)
            jump[j, i] = np.sqrt(rate)
            jdagj = jump.conj().T @ jump
            dissipator += (np.kron(jump.conj(), jump)
                - 0.5 * np.kron(ident, jdagj)
                - 0.5 * np.kron(jdagj.T, ident))
    generator = (1.0 - coherence) * dissipator + coherence * coherent
    rho = expm(generator * duration) @ rho0.reshape(-1, order="F")
    rho = rho.reshape((n, n), order="F")
    rho = (rho + rho.conj().T) / 2
    probabilities = np.clip(np.real(np.diag(rho)), 0.0, None)
    total = probabilities.sum()
    if total <= 0:
        raise ArithmeticError("Walk produced invalid probability distribution")
    return probabilities / total
