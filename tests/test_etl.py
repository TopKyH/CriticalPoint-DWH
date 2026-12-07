from pathlib import Path

import numpy as np
import pandas as pd

from etl.database import connect_database
from etl.loader import load_raw
from etl.quality_checks import run_quality_checks


def test_raw_loader_and_dq_audit_preserve_dirty_rows(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw"
    raw_dir.mkdir()
    runs = pd.DataFrame(
        [
            {
                "run_id": "run-1",
                "model": "ising",
                "lattice_size": 8,
                "temperature": 2.2,
                "delta": 0.0,
                "field": 0.0,
                "coupling": 1.0,
                "seed": 1,
                "n_samples": 2,
                "magnetization": 0.5,
                "signed_magnetization": 0.0,
                "energy": -1.5,
                "susceptibility": 0.1,
                "heat_capacity": 0.2,
                "binder_cumulant": 0.6,
            }
        ]
    )
    sweeps = pd.DataFrame(
        [
            {"run_id": "run-1", "sweep_index": 0, "magnetization": 0.5, "energy": -1.5},
            {"run_id": "run-1", "sweep_index": 1, "magnetization": -0.5, "energy": -1.5},
        ]
    )
    lab = pd.DataFrame(
        [
            {
                "lab_record_id": "lab-1",
                "run_id": "run-1",
                "model": "ising",
                "lattice_size": 8,
                "temperature": 2.2,
                "repetition": 0,
                "sensor_id": "MAGNETOMETER-01",
                "measurement_type": "magnetization",
                "value": 1.2,
                "measured_at": "2026-01-01T00:00:00Z",
            }
        ]
    )
    missing = lab.iloc[[0]].copy()
    missing["lab_record_id"] = "lab-2"
    missing["value"] = np.nan
    lab = pd.concat([lab, lab, missing], ignore_index=True)
    runs.to_csv(raw_dir / "simulation_runs.csv", index=False)
    sweeps.to_csv(raw_dir / "mc_sweeps.csv", index=False)
    lab.to_csv(raw_dir / "lab_measurements.csv", index=False)

    database = connect_database(duckdb_path=tmp_path / "warehouse.duckdb")
    counts = load_raw(database, raw_dir, batch_id="batch-test")
    quality = run_quality_checks(database, "batch-test")
    assert counts["run_rows"] == 1
    assert counts["sweep_rows"] == 2
    assert counts["lab_rows"] == 3
    assert quality["duplicate_lab_record"] == 1
    assert quality["missing_lab_value"] == 1
    assert quality["nonphysical_lab_magnetization"] == 2
    audit = database.read("SELECT * FROM raw.dq_audit_log")
    assert len(audit) == 8
    database.close()
