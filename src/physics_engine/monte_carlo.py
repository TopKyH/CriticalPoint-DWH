from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import numpy as np
from numba import njit
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]
IntArray = NDArray[np.int8]


@dataclass(frozen=True)
class SimulationResult:
    run_id: str
    model: str
    lattice_size: int
    temperature: float
    delta: float
    field: float
    coupling: float
    boltzmann_constant: float
    seed: int
    thermalization_sweeps: int
    measurement_sweeps: int
    thinning: int
    magnetization_series: FloatArray
    energy_series: FloatArray

    @property
    def n_samples(self) -> int:
        return self.magnetization_series.size

    def summary(self) -> dict[str, float | int | str]:
        m = self.magnetization_series
        e = self.energy_series
        m2 = np.mean(m**2)
        m4 = np.mean(m**4)
        binder = np.nan if m2 == 0.0 else 1.0 - m4 / (3.0 * m2**2)
        kbt = self.boltzmann_constant * self.temperature
        n_sites = self.lattice_size**2
        return {
            "run_id": self.run_id,
            "model": self.model,
            "lattice_size": self.lattice_size,
            "temperature": self.temperature,
            "delta": self.delta,
            "field": self.field,
            "coupling": self.coupling,
            "seed": self.seed,
            "n_samples": self.n_samples,
            "magnetization": float(np.mean(np.abs(m))),
            "signed_magnetization": float(np.mean(m)),
            "energy": float(np.mean(e)),
            "susceptibility": float(
                n_sites * (m2 - np.mean(np.abs(m)) ** 2) / kbt
            ),
            "heat_capacity": float(n_sites * np.var(e) / kbt**2),
            "binder_cumulant": float(binder),
        }


@njit(cache=True)
def _total_energy(
    spins: IntArray, coupling: float, delta: float, field: float
) -> float:
    size = spins.shape[0]
    bond_energy = 0.0
    onsite_energy = 0.0
    for row in range(size):
        for col in range(size):
            spin = spins[row, col]
            bond_energy += spin * (
                spins[(row + 1) % size, col] + spins[row, (col + 1) % size]
            )
            onsite_energy += delta * spin * spin - field * spin
    return -coupling * bond_energy + onsite_energy


@njit(cache=True)
def _run_metropolis(
    spins: IntArray,
    temperature: float,
    coupling: float,
    delta: float,
    field: float,
    boltzmann_constant: float,
    thermalization_sweeps: int,
    measurement_sweeps: int,
    thinning: int,
    seed: int,
    spin_count: int,
) -> tuple[FloatArray, FloatArray]:
    np.random.seed(seed)
    size = spins.shape[0]
    n_sites = size * size
    beta = 1.0 / (boltzmann_constant * temperature)
    n_samples = measurement_sweeps // thinning
    magnetization = np.empty(n_samples, dtype=np.float64)
    energy = np.empty(n_samples, dtype=np.float64)
    sample_index = 0

    for sweep in range(thermalization_sweeps + measurement_sweeps):
        for _ in range(n_sites):
            row = np.random.randint(0, size)
            col = np.random.randint(0, size)
            old_spin = spins[row, col]
            if spin_count == 2:
                new_spin = -old_spin
            else:
                new_spin = np.random.randint(-1, 2)
                while new_spin == old_spin:
                    new_spin = np.random.randint(-1, 2)
            neighbors = (
                spins[(row - 1) % size, col]
                + spins[(row + 1) % size, col]
                + spins[row, (col - 1) % size]
                + spins[row, (col + 1) % size]
            )
            spin_change = new_spin - old_spin
            energy_change = (
                -coupling * spin_change * neighbors
                + delta * (new_spin * new_spin - old_spin * old_spin)
                - field * spin_change
            )
            if energy_change <= 0.0 or np.random.random() < np.exp(-beta * energy_change):
                spins[row, col] = new_spin

        if sweep >= thermalization_sweeps and (sweep - thermalization_sweeps) % thinning == 0:
            magnetization[sample_index] = np.sum(spins) / n_sites
            energy[sample_index] = _total_energy(spins, coupling, delta, field) / n_sites
            sample_index += 1

    return magnetization, energy


def lattice_energy(
    spins: NDArray[np.integer],
    coupling: float = 1.0,
    delta: float = 0.0,
    field: float = 0.0,
) -> float:
    array = np.ascontiguousarray(spins, dtype=np.int8)
    if array.ndim != 2 or array.shape[0] != array.shape[1]:
        raise ValueError("spins must be a square 2D lattice")
    return float(_total_energy(array, coupling, delta, field))


def simulate(
    model: Literal["ising", "blume-capel"],
    lattice_size: int,
    temperature: float,
    *,
    delta: float = 0.0,
    field: float = 0.0,
    coupling: float = 1.0,
    boltzmann_constant: float = 1.0,
    thermalization_sweeps: int = 1500,
    measurement_sweeps: int = 6000,
    thinning: int = 3,
    seed: int = 1,
    initial_state: Literal["hot", "cold"] = "hot",
) -> SimulationResult:
    if model not in ("ising", "blume-capel"):
        raise ValueError(f"unsupported model: {model}")
    if lattice_size < 2:
        raise ValueError("lattice_size must be at least 2")
    if temperature <= 0 or boltzmann_constant <= 0 or coupling <= 0:
        raise ValueError("temperature, coupling and boltzmann_constant must be positive")
    if model == "ising" and delta != 0.0:
        raise ValueError("delta must be zero for the Ising model")
    if min(thermalization_sweeps, measurement_sweeps, thinning) < 1:
        raise ValueError("sweep counts and thinning must be positive")
    if measurement_sweeps % thinning:
        raise ValueError("measurement_sweeps must be divisible by thinning")

    rng = np.random.default_rng(seed)
    if initial_state == "cold":
        spins = np.ones((lattice_size, lattice_size), dtype=np.int8)
    elif initial_state == "hot":
        values = np.array([-1, 1] if model == "ising" else [-1, 0, 1], dtype=np.int8)
        spins = rng.choice(values, size=(lattice_size, lattice_size)).astype(np.int8)
    else:
        raise ValueError("initial_state must be 'hot' or 'cold'")

    m, e = _run_metropolis(
        spins,
        temperature,
        coupling,
        delta,
        field,
        boltzmann_constant,
        thermalization_sweeps,
        measurement_sweeps,
        thinning,
        seed + 1,
        2 if model == "ising" else 3,
    )
    run_id = f"{model}-L{lattice_size}-T{temperature:.6f}-D{delta:.4f}-s{seed}"
    return SimulationResult(
        run_id=run_id,
        model=model,
        lattice_size=lattice_size,
        temperature=temperature,
        delta=delta,
        field=field,
        coupling=coupling,
        boltzmann_constant=boltzmann_constant,
        seed=seed,
        thermalization_sweeps=thermalization_sweeps,
        measurement_sweeps=measurement_sweeps,
        thinning=thinning,
        magnetization_series=m,
        energy_series=e,
    )
