CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS staging;
CREATE SCHEMA IF NOT EXISTS dds;
CREATE SCHEMA IF NOT EXISTS marts;

CREATE TABLE IF NOT EXISTS raw.simulation_runs (
    run_id VARCHAR,
    model VARCHAR,
    lattice_size INTEGER,
    temperature DOUBLE,
    delta DOUBLE,
    field DOUBLE,
    coupling DOUBLE,
    seed BIGINT,
    n_samples INTEGER,
    magnetization DOUBLE,
    signed_magnetization DOUBLE,
    energy DOUBLE,
    susceptibility DOUBLE,
    heat_capacity DOUBLE,
    binder_cumulant DOUBLE
);

CREATE TABLE IF NOT EXISTS raw.mc_sweeps (
    run_id VARCHAR,
    sweep_index INTEGER,
    magnetization DOUBLE,
    energy DOUBLE
);

CREATE TABLE IF NOT EXISTS raw.lab_measurements (
    lab_record_id VARCHAR,
    run_id VARCHAR,
    model VARCHAR,
    lattice_size INTEGER,
    temperature DOUBLE,
    repetition INTEGER,
    sensor_id VARCHAR,
    measurement_type VARCHAR,
    value DOUBLE,
    measured_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS raw.ingestion_batches (
    batch_id VARCHAR PRIMARY KEY,
    source_path VARCHAR,
    loaded_at TIMESTAMPTZ,
    run_rows BIGINT,
    sweep_rows BIGINT,
    lab_rows BIGINT
);

CREATE TABLE IF NOT EXISTS raw.dq_audit_log (
    audit_id VARCHAR PRIMARY KEY,
    batch_id VARCHAR,
    check_name VARCHAR,
    severity VARCHAR,
    failed_rows BIGINT,
    details_json VARCHAR,
    created_at TIMESTAMPTZ
);
