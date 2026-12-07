from pathlib import Path

import pytest
from pydantic import ValidationError

from criticalpoint.config import load_config
from etl.database import connect_database
from etl.schemas import LabMeasurementContract, SimulationRunContract


def test_duckdb_connection_executes_scripts_and_reads_data(tmp_path: Path) -> None:
    database = connect_database(duckdb_path=tmp_path / "test.duckdb")
    database.execute("CREATE SCHEMA IF NOT EXISTS raw")
    database.execute("CREATE TABLE raw.values (value INTEGER)")
    database.execute("INSERT INTO raw.values VALUES (1), (2)")
    result = database.read("SELECT sum(value) AS total FROM raw.values")
    assert result.loc[0, "total"] == 3
    database.close()


def test_default_experiment_config_is_valid() -> None:
    config = load_config()
    assert config.simulation.models[0].name == "ising"
    assert config.analysis.bootstrap_samples > 0


def test_config_rejects_incompatible_thinning() -> None:
    config = load_config().model_dump()
    config["simulation"]["thinning"] = 7
    with pytest.raises(ValidationError, match="divisible"):
        load_config().model_validate(config)


def test_simulation_contract_enforces_physical_magnetization() -> None:
    values = {
        "run_id": "run",
        "model": "ising",
        "lattice_size": 8,
        "temperature": 2.2,
        "delta": 0.0,
        "field": 0.0,
        "coupling": 1.0,
        "seed": 1,
        "n_samples": 100,
        "magnetization": 1.2,
        "signed_magnetization": 0.8,
        "energy": -1.0,
        "susceptibility": 0.2,
        "heat_capacity": 0.1,
        "binder_cumulant": 0.6,
    }
    with pytest.raises(ValidationError):
        SimulationRunContract.model_validate(values)


def test_raw_lab_contract_allows_missing_and_dq_outliers() -> None:
    measurement = LabMeasurementContract.model_validate(
        {
            "lab_record_id": "lab-1",
            "run_id": "run",
            "model": "ising",
            "lattice_size": 8,
            "temperature": 2.2,
            "repetition": 0,
            "sensor_id": "MAGNETOMETER-01",
            "measurement_type": "magnetization",
            "value": 1.1,
            "measured_at": "2026-01-01T00:00:00Z",
        }
    )
    assert measurement.value == 1.1
    assert LabMeasurementContract.model_validate(
        {**measurement.model_dump(), "value": None}
    ).value is None
