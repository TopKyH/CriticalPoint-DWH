from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError

LOGGER = logging.getLogger(__name__)
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Database:
    engine: Engine
    backend: str

    def execute_script(self, path: str | Path) -> None:
        script = Path(path).read_text(encoding="utf-8")
        statements = [statement.strip() for statement in script.split(";") if statement.strip()]
        if self.backend == "duckdb":
            # DuckDB verifies FK deletes against the transaction's original snapshot.
            with self.engine.connect() as connection:
                for statement in statements:
                    connection.exec_driver_sql(statement)
                    connection.commit()
            return
        with self.engine.begin() as connection:
            for statement in statements:
                connection.exec_driver_sql(statement)

    def execute(self, statement: str, parameters: dict[str, object] | None = None) -> None:
        with self.engine.begin() as connection:
            connection.execute(text(statement), parameters or {})

    def read(self, statement: str, parameters: dict[str, object] | None = None) -> pd.DataFrame:
        with self.engine.connect() as connection:
            return pd.read_sql(text(statement), connection, params=parameters)

    def close(self) -> None:
        self.engine.dispose()


def connect_database(
    url: str | None = None,
    duckdb_path: str | Path = "data/criticalpoint.duckdb",
) -> Database:
    configured_url = url or os.getenv("DATABASE_URL")
    if configured_url:
        try:
            engine = create_engine(configured_url, pool_pre_ping=True)
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            LOGGER.info("connected to PostgreSQL")
            return Database(engine=engine, backend="postgresql")
        except SQLAlchemyError as error:
            LOGGER.warning("PostgreSQL unavailable, using DuckDB: %s", error)
    path = Path(duckdb_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"duckdb:///{path}")
    LOGGER.info("connected to DuckDB at %s", path)
    return Database(engine=engine, backend="duckdb")
