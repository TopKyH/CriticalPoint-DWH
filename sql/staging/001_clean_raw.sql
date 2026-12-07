DELETE FROM staging.clean_simulation_runs;
INSERT INTO staging.clean_simulation_runs
SELECT run_id, model, lattice_size, temperature, delta, field, coupling, seed,
       n_samples, magnetization, signed_magnetization, energy, susceptibility,
       heat_capacity, binder_cumulant
FROM (
    SELECT *, row_number() OVER (PARTITION BY run_id ORDER BY run_id) AS duplicate_rank
    FROM raw.simulation_runs
) ranked
WHERE duplicate_rank = 1
  AND temperature > 0
  AND abs(magnetization) <= 1
  AND abs(signed_magnetization) <= 1;

DELETE FROM staging.clean_mc_sweeps;
INSERT INTO staging.clean_mc_sweeps
SELECT run_id, sweep_index, magnetization, energy
FROM (
    SELECT *, row_number() OVER (
        PARTITION BY run_id, sweep_index ORDER BY sweep_index
    ) AS duplicate_rank
    FROM raw.mc_sweeps
) ranked
WHERE duplicate_rank = 1 AND abs(magnetization) <= 1;

DELETE FROM staging.clean_lab_measurements;
INSERT INTO staging.clean_lab_measurements
SELECT lab_record_id, run_id, model, lattice_size, temperature, repetition,
       sensor_id, measurement_type, value, measured_at
FROM (
    SELECT *, row_number() OVER (
        PARTITION BY lab_record_id ORDER BY measured_at
    ) AS duplicate_rank
    FROM raw.lab_measurements
) ranked
WHERE duplicate_rank = 1
  AND value IS NOT NULL
  AND temperature > 0
  AND (measurement_type <> 'magnetization' OR abs(value) <= 1);
