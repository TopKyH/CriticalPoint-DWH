CREATE TABLE IF NOT EXISTS staging.clean_simulation_runs AS
SELECT * FROM raw.simulation_runs WHERE false;

CREATE TABLE IF NOT EXISTS staging.clean_mc_sweeps AS
SELECT * FROM raw.mc_sweeps WHERE false;

CREATE TABLE IF NOT EXISTS staging.clean_lab_measurements AS
SELECT * FROM raw.lab_measurements WHERE false;

CREATE TABLE IF NOT EXISTS dds.dim_models (
    model_key VARCHAR PRIMARY KEY,
    model_name VARCHAR UNIQUE,
    spin_states VARCHAR,
    dimensions INTEGER,
    reference_tc DOUBLE
);

CREATE TABLE IF NOT EXISTS dds.dim_lattices (
    lattice_key VARCHAR PRIMARY KEY,
    lattice_size INTEGER UNIQUE,
    dimensions INTEGER,
    n_sites INTEGER,
    boundary_condition VARCHAR
);

CREATE TABLE IF NOT EXISTS dds.fact_mc_runs (
    run_id VARCHAR PRIMARY KEY,
    model_key VARCHAR REFERENCES dds.dim_models(model_key),
    lattice_key VARCHAR REFERENCES dds.dim_lattices(lattice_key),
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

CREATE TABLE IF NOT EXISTS dds.fact_mc_sweeps (
    run_id VARCHAR REFERENCES dds.fact_mc_runs(run_id),
    model_key VARCHAR REFERENCES dds.dim_models(model_key),
    lattice_key VARCHAR REFERENCES dds.dim_lattices(lattice_key),
    sweep_index INTEGER,
    magnetization DOUBLE,
    energy DOUBLE,
    PRIMARY KEY (run_id, sweep_index)
);

CREATE TABLE IF NOT EXISTS dds.fact_lab_sensors (
    lab_record_id VARCHAR PRIMARY KEY,
    run_id VARCHAR REFERENCES dds.fact_mc_runs(run_id),
    model_key VARCHAR REFERENCES dds.dim_models(model_key),
    lattice_key VARCHAR REFERENCES dds.dim_lattices(lattice_key),
    repetition INTEGER,
    sensor_id VARCHAR,
    measurement_type VARCHAR,
    value DOUBLE,
    measured_at TIMESTAMPTZ
);
