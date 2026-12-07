import numpy as np
import pandas as pd
import pytest

from physics_engine.synthetic_lab import generate_lab_measurements


def summaries() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "run_id": f"run-{index}",
                "model": "ising",
                "lattice_size": 8,
                "temperature": 2.0 + index * 0.1,
                "magnetization": 0.8,
                "energy": -1.5,
            }
            for index in range(20)
        ]
    )


def test_generator_produces_reproducible_missing_values_and_duplicates() -> None:
    kwargs = {
        "seed": 42,
        "repetitions": 4,
        "missing_fraction": 0.1,
        "duplicate_fraction": 0.1,
    }
    first = generate_lab_measurements(summaries(), **kwargs)
    second = generate_lab_measurements(summaries(), **kwargs)
    pd.testing.assert_frame_equal(first, second)
    assert first["value"].isna().sum() > 0
    assert first["lab_record_id"].duplicated().sum() > 0
    assert set(first["measurement_type"]) == {"magnetization", "energy"}
    assert first["lab_record_id"].is_unique is False


def test_zero_noise_and_drift_reproduce_clean_observables() -> None:
    result = generate_lab_measurements(
        summaries().head(1),
        repetitions=2,
        relative_noise=0.0,
        absolute_noise=0.0,
        missing_fraction=0.0,
        duplicate_fraction=0.0,
        drift_per_run=0.0,
    )
    assert np.allclose(result.loc[result["measurement_type"] == "magnetization", "value"], 0.8)
    assert np.allclose(result.loc[result["measurement_type"] == "energy", "value"], -1.5)


def test_invalid_noise_settings_are_rejected() -> None:
    with pytest.raises(ValueError, match="fractions"):
        generate_lab_measurements(summaries(), missing_fraction=1.0)
    with pytest.raises(ValueError, match="noise"):
        generate_lab_measurements(summaries(), relative_noise=-0.1)
