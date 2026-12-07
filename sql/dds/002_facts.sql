INSERT INTO dds.fact_mc_runs
SELECT run_id, model, 'L' || CAST(lattice_size AS VARCHAR), temperature,
       delta, field, coupling, seed, n_samples, magnetization,
       signed_magnetization, energy, susceptibility, heat_capacity, binder_cumulant
FROM staging.clean_simulation_runs;

INSERT INTO dds.fact_mc_sweeps
SELECT sweeps.run_id, runs.model, 'L' || CAST(runs.lattice_size AS VARCHAR),
       sweeps.sweep_index, sweeps.magnetization, sweeps.energy
FROM staging.clean_mc_sweeps sweeps
JOIN staging.clean_simulation_runs runs USING (run_id);

INSERT INTO dds.fact_lab_sensors
SELECT lab.lab_record_id, lab.run_id, runs.model,
       'L' || CAST(runs.lattice_size AS VARCHAR), lab.repetition,
       lab.sensor_id, lab.measurement_type, lab.value, lab.measured_at
FROM staging.clean_lab_measurements lab
JOIN staging.clean_simulation_runs runs USING (run_id);
