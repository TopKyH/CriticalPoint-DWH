from __future__ import annotations

import numpy as np
from scipy.optimize import brentq

IS_CRITICAL_TEMPERATURE = 2.0 / np.log1p(np.sqrt(2.0))


def ising_critical_temperature(coupling: float = 1.0, boltzmann_constant: float = 1.0) -> float:
    if coupling <= 0 or boltzmann_constant <= 0:
        raise ValueError("coupling and boltzmann_constant must be positive")
    return float(2.0 * coupling / (boltzmann_constant * np.log1p(np.sqrt(2.0))))


def onsager_magnetization(
    temperature: float | np.ndarray,
    coupling: float = 1.0,
    boltzmann_constant: float = 1.0,
) -> float | np.ndarray:
    temperatures = np.asarray(temperature, dtype=float)
    if np.any(temperatures <= 0):
        raise ValueError("temperature must be positive")
    tc = ising_critical_temperature(coupling, boltzmann_constant)
    k = 2.0 * coupling / (boltzmann_constant * temperatures)
    ordered = temperatures < tc
    magnetization = np.zeros_like(temperatures)
    sinh_k = np.sinh(k[ordered]) if ordered.ndim else np.sinh(k)
    if ordered.ndim:
        magnetization[ordered] = (1.0 - sinh_k ** (-4)) ** 0.125
    elif ordered:
        magnetization = np.asarray((1.0 - sinh_k ** (-4)) ** 0.125)
    return float(magnetization) if magnetization.ndim == 0 else magnetization


def _mean_field_ising_scalar(
    temperature: float,
    field: float,
    coupling: float,
    boltzmann_constant: float,
    coordination: int,
) -> float:
    beta = 1.0 / (boltzmann_constant * temperature)
    scale = beta * coordination * coupling
    if field == 0.0:
        if temperature >= coordination * coupling / boltzmann_constant:
            return 0.0
        lower = 1e-12
        upper = 1.0
    else:
        lower, upper = -1.0, 1.0
    return brentq(
        lambda m: np.tanh(scale * m + beta * field) - m,
        lower,
        upper,
        xtol=1e-12,
    )


def mean_field_ising(
    temperature: float | np.ndarray,
    field: float = 0.0,
    coupling: float = 1.0,
    boltzmann_constant: float = 1.0,
    coordination: int = 4,
) -> float | np.ndarray:
    temperatures = np.asarray(temperature, dtype=float)
    if np.any(temperatures <= 0):
        raise ValueError("temperature must be positive")
    values = [
        _mean_field_ising_scalar(t, field, coupling, boltzmann_constant, coordination)
        for t in temperatures.ravel()
    ]
    result = np.asarray(values).reshape(temperatures.shape)
    return float(result) if result.ndim == 0 else result


def mean_field_blume_capel(
    temperature: float,
    delta: float,
    field: float = 0.0,
    coupling: float = 1.0,
    boltzmann_constant: float = 1.0,
    coordination: int = 4,
    tolerance: float = 1e-11,
    max_iterations: int = 10000,
) -> tuple[float, float]:
    if temperature <= 0 or coupling <= 0 or boltzmann_constant <= 0:
        raise ValueError("temperature, coupling and boltzmann_constant must be positive")
    beta = 1.0 / (boltzmann_constant * temperature)
    m, q = 0.5, 0.8
    for _ in range(max_iterations):
        field_term = beta * (coordination * coupling * m + field)
        crystal_weight = np.exp(-beta * delta)
        denominator = 1.0 + 2.0 * crystal_weight * np.cosh(field_term)
        next_m = 2.0 * crystal_weight * np.sinh(field_term) / denominator
        next_q = 2.0 * crystal_weight * np.cosh(field_term) / denominator
        # Damping avoids two-cycle oscillations close to first-order boundaries.
        next_m = 0.5 * (m + next_m)
        next_q = 0.5 * (q + next_q)
        if abs(next_m - m) < tolerance and abs(next_q - q) < tolerance:
            return float(next_m), float(next_q)
        m, q = next_m, next_q
    raise RuntimeError("mean-field Blume-Capel iteration did not converge")


def mean_field_tricritical_point(
    coupling: float = 1.0,
    boltzmann_constant: float = 1.0,
    coordination: int = 4,
) -> tuple[float, float]:
    temperature = coordination * coupling / (3.0 * boltzmann_constant)
    delta = 2.0 * coordination * coupling * np.log(2.0) / 3.0
    return float(temperature), float(delta)
