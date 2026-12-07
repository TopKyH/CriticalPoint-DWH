CREATE TABLE IF NOT EXISTS marts.mart_thermodynamics (
    run_id VARCHAR PRIMARY KEY,
    model VARCHAR,
    lattice_size INTEGER,
    temperature DOUBLE,
    delta DOUBLE,
    magnetization DOUBLE,
    energy DOUBLE,
    susceptibility DOUBLE,
    heat_capacity DOUBLE,
    binder_cumulant DOUBLE,
    onsager_magnetization DOUBLE,
    lab_magnetization DOUBLE,
    lab_energy DOUBLE,
    lab_magnetization_std DOUBLE,
    lab_energy_std DOUBLE,
    lab_measurement_count BIGINT
);

CREATE TABLE IF NOT EXISTS marts.mart_binder_crossing (
    crossing_id VARCHAR PRIMARY KEY,
    model VARCHAR,
    small_lattice INTEGER,
    large_lattice INTEGER,
    tc_estimate DOUBLE,
    tc_standard_error DOUBLE,
    crossing_temperatures_json VARCHAR,
    n_bootstrap INTEGER,
    created_at TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS marts.mart_plan_fact_errors (
    run_id VARCHAR,
    model VARCHAR,
    lattice_size INTEGER,
    temperature DOUBLE,
    comparison VARCHAR,
    observable VARCHAR,
    actual DOUBLE,
    predicted DOUBLE,
    error DOUBLE,
    absolute_error DOUBLE,
    squared_error DOUBLE,
    PRIMARY KEY (run_id, comparison, observable)
);

CREATE TABLE IF NOT EXISTS marts.mart_plan_fact_metrics (
    model VARCHAR,
    comparison VARCHAR,
    observable VARCHAR,
    n_points BIGINT,
    rmse DOUBLE,
    r2 DOUBLE,
    bias DOUBLE,
    refreshed_at TIMESTAMPTZ,
    PRIMARY KEY (model, comparison, observable)
);
