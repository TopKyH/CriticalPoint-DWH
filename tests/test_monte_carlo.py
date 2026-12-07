import numpy as np
import pytest

from physics_engine.monte_carlo import lattice_energy, simulate


def test_periodic_lattice_energy_counts_each_bond_once() -> None:
    spins = np.ones((2, 2), dtype=np.int8)
    assert lattice_energy(spins) == pytest.approx(-8.0)
    assert lattice_energy(spins, delta=1.5, field=0.2) == pytest.approx(-2.8)


def test_low_temperature_ising_retains_ordered_state() -> None:
    result = simulate(
        "ising",
        4,
        0.1,
        thermalization_sweeps=10,
        measurement_sweeps=30,
        thinning=3,
        seed=4,
        initial_state="cold",
    )
    np.testing.assert_allclose(result.magnetization_series, 1.0)
    np.testing.assert_allclose(result.energy_series, -2.0)
    summary = result.summary()
    assert summary["binder_cumulant"] == pytest.approx(2.0 / 3.0)
    assert summary["heat_capacity"] == pytest.approx(0.0)


def test_strong_crystal_field_suppresses_spins() -> None:
    result = simulate(
        "blume-capel",
        4,
        0.05,
        delta=10.0,
        thermalization_sweeps=30,
        measurement_sweeps=30,
        thinning=3,
        seed=5,
        initial_state="cold",
    )
    np.testing.assert_allclose(result.magnetization_series, 0.0)
    np.testing.assert_allclose(result.energy_series, 0.0)
    assert np.isnan(result.summary()["binder_cumulant"])


def test_simulation_is_reproducible_and_observables_match_series() -> None:
    kwargs = {
        "lattice_size": 4,
        "temperature": 2.2,
        "thermalization_sweeps": 20,
        "measurement_sweeps": 60,
        "thinning": 3,
        "seed": 17,
    }
    first = simulate("ising", **kwargs)
    second = simulate("ising", **kwargs)
    np.testing.assert_array_equal(first.magnetization_series, second.magnetization_series)
    np.testing.assert_array_equal(first.energy_series, second.energy_series)
    summary = first.summary()
    assert summary["magnetization"] == pytest.approx(
        np.mean(np.abs(first.magnetization_series))
    )
    assert summary["susceptibility"] >= 0.0


def test_invalid_simulation_parameters_are_rejected() -> None:
    with pytest.raises(ValueError, match="delta"):
        simulate("ising", 4, 2.0, delta=1.0)
    with pytest.raises(ValueError, match="divisible"):
        simulate("ising", 4, 2.0, measurement_sweeps=10, thinning=3)
