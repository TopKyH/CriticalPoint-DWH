import numpy as np
import pytest

from physics_engine.analytical import (
    ising_critical_temperature,
    mean_field_blume_capel,
    mean_field_ising,
    mean_field_tricritical_point,
    onsager_magnetization,
)


def test_onsager_critical_temperature_and_limits() -> None:
    tc = ising_critical_temperature()
    assert tc == pytest.approx(2.269185314213)
    assert onsager_magnetization(tc) == 0.0
    assert onsager_magnetization(3.0) == 0.0
    assert onsager_magnetization(1.0) == pytest.approx(0.999275752, abs=1e-9)


def test_onsager_supports_temperature_arrays() -> None:
    values = onsager_magnetization(np.array([1.5, 2.0, 3.0]))
    assert values.shape == (3,)
    assert np.all(np.diff(values) <= 0.0)


def test_mean_field_ising_has_correct_critical_point() -> None:
    assert mean_field_ising(4.1) == 0.0
    assert mean_field_ising(4.0) == 0.0
    assert mean_field_ising(3.0) == pytest.approx(0.775516314, abs=1e-9)
    assert mean_field_ising(3.0, field=0.1) == pytest.approx(
        -mean_field_ising(3.0, field=-0.1), abs=1e-12
    )


def test_blume_capel_mean_field_limits_and_tricritical_point() -> None:
    magnetization, density = mean_field_blume_capel(3.0, delta=1.0)
    assert 0.0 < magnetization < 1.0
    assert 0.0 < density <= 1.0
    zero_m, zero_q = mean_field_blume_capel(0.1, delta=10.0)
    assert zero_m == pytest.approx(0.0, abs=1e-10)
    assert zero_q == pytest.approx(0.0, abs=1e-10)
    temperature, delta = mean_field_tricritical_point()
    assert temperature == pytest.approx(4.0 / 3.0)
    assert delta == pytest.approx(8.0 * np.log(2.0) / 3.0)
