from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pandas as pd
from pydantic import BaseModel

from etl.database import PROJECT_ROOT, Database
from etl.schemas import LabMeasurementContract, SimulationRunContract, SweepContract

RAW_DDL = PROJECT_ROOT / "sql" / "ddl" / "001_raw.sql"


def _validated_frame(
    frame: pd.DataFrame,
    contract: type[BaseModel],
) -> pd.DataFrame:
    records = frame.astype(object).where(pd.notna(frame), None).to_dict(orient="records")
    validated = [contract.model_validate(record).model_dump() for record in records]
    return pd.DataFrame(validated, columns=frame.columns)


def load_raw(
    database: Database,
    raw_dir: str | Path = "data/raw",
    batch_id: str | None = None,
) -> dict[str, int | str]:
    source = Path(raw_dir)
    runs = _validated_frame(pd.read_csv(source / "simulation_runs.csv"), SimulationRunContract)
    sweeps = _validated_frame(pd.read_csv(source / "mc_sweeps.csv"), SweepContract)
    lab = _validated_frame(pd.read_csv(source / "lab_measurements.csv"), LabMeasurementContract)
    batch = batch_id or uuid4().hex

    database.execute_script(RAW_DDL)
    with database.engine.begin() as connection:
        for table in ("lab_measurements", "mc_sweeps", "simulation_runs"):
            connection.exec_driver_sql(f"DELETE FROM raw.{table}")
        runs.to_sql("simulation_runs", connection, schema="raw", if_exists="append", index=False)
        sweeps.to_sql("mc_sweeps", connection, schema="raw", if_exists="append", index=False)
        lab.to_sql("lab_measurements", connection, schema="raw", if_exists="append", index=False)
        pd.DataFrame(
            [
                {
                    "batch_id": batch,
                    "source_path": str(source),
                    "loaded_at": pd.Timestamp.now(tz="UTC"),
                    "run_rows": len(runs),
                    "sweep_rows": len(sweeps),
                    "lab_rows": len(lab),
                }
            ]
        ).to_sql("ingestion_batches", connection, schema="raw", if_exists="append", index=False)
    return {
        "batch_id": batch,
        "run_rows": len(runs),
        "sweep_rows": len(sweeps),
        "lab_rows": len(lab),
    }
