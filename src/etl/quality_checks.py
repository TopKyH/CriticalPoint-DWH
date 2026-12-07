from __future__ import annotations

import json

import pandas as pd

from etl.database import Database

CHECKS = (
    (
        "duplicate_run_id",
        "warning",
        """SELECT count(*) AS failed_rows FROM (
            SELECT run_id FROM raw.simulation_runs GROUP BY run_id HAVING count(*) > 1
        ) duplicates""",
    ),
    (
        "duplicate_sweep",
        "warning",
        """SELECT count(*) AS failed_rows FROM (
            SELECT run_id, sweep_index FROM raw.mc_sweeps
            GROUP BY run_id, sweep_index HAVING count(*) > 1
        ) duplicates""",
    ),
    (
        "duplicate_lab_record",
        "warning",
        """SELECT count(*) AS failed_rows FROM (
            SELECT lab_record_id FROM raw.lab_measurements
            GROUP BY lab_record_id HAVING count(*) > 1
        ) duplicates""",
    ),
    (
        "missing_lab_value",
        "warning",
        "SELECT count(*) AS failed_rows FROM raw.lab_measurements WHERE value IS NULL",
    ),
    (
        "nonphysical_lab_magnetization",
        "error",
        """SELECT count(*) AS failed_rows FROM raw.lab_measurements
        WHERE measurement_type = 'magnetization' AND abs(value) > 1.0""",
    ),
    (
        "nonphysical_run_magnetization",
        "error",
        """SELECT count(*) AS failed_rows FROM raw.simulation_runs
        WHERE abs(magnetization) > 1.0 OR abs(signed_magnetization) > 1.0""",
    ),
    (
        "orphan_lab_run",
        "error",
        """SELECT count(*) AS failed_rows FROM raw.lab_measurements lab
        LEFT JOIN raw.simulation_runs runs USING (run_id) WHERE runs.run_id IS NULL""",
    ),
    (
        "invalid_temperature",
        "error",
        """SELECT count(*) AS failed_rows FROM raw.simulation_runs WHERE temperature <= 0
        UNION ALL SELECT count(*) FROM raw.lab_measurements WHERE temperature <= 0""",
    ),
)


def run_quality_checks(database: Database, batch_id: str) -> dict[str, int]:
    database.execute(
        "DELETE FROM raw.dq_audit_log WHERE batch_id = :batch_id", {"batch_id": batch_id}
    )
    results: dict[str, int] = {}
    for name, severity, query in CHECKS:
        count_frame = database.read(query)
        failed_rows = int(count_frame["failed_rows"].sum())
        results[name] = failed_rows
        audit = pd.DataFrame(
            [
                {
                    "audit_id": f"{batch_id}-{name}",
                    "batch_id": batch_id,
                    "check_name": name,
                    "severity": severity,
                    "failed_rows": failed_rows,
                    "details_json": json.dumps({"source": "raw", "query": name}),
                    "created_at": pd.Timestamp.now(tz="UTC"),
                }
            ]
        )
        with database.engine.begin() as connection:
            audit.to_sql("dq_audit_log", connection, schema="raw", if_exists="append", index=False)
    return results
