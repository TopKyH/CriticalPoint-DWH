from etl.database import PROJECT_ROOT, Database

SQL_STEPS = (
    "ddl/001_raw.sql",
    "ddl/002_dds.sql",
    "ddl/003_marts.sql",
    "staging/001_clean_raw.sql",
    "dds/001_dimensions.sql",
    "dds/002_facts.sql",
    "marts/001_thermodynamics.sql",
    "marts/002_plan_fact.sql",
)


def transform_warehouse(database: Database) -> None:
    for step in SQL_STEPS:
        database.execute_script(PROJECT_ROOT / "sql" / step)
