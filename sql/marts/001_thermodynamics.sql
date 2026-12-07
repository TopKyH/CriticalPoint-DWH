DELETE FROM marts.mart_plan_fact_metrics;
DELETE FROM marts.mart_plan_fact_errors;
DELETE FROM marts.mart_thermodynamics;

WITH lab_pivot AS (
    SELECT run_id,
           avg(value) FILTER (WHERE measurement_type = 'magnetization') AS lab_magnetization,
           avg(value) FILTER (WHERE measurement_type = 'energy') AS lab_energy,
           stddev_samp(value) FILTER (
               WHERE measurement_type = 'magnetization'
           ) AS lab_magnetization_std,
           stddev_samp(value) FILTER (WHERE measurement_type = 'energy') AS lab_energy_std,
           count(*) AS lab_measurement_count
    FROM dds.fact_lab_sensors
    GROUP BY run_id
)
INSERT INTO marts.mart_thermodynamics
SELECT runs.run_id, runs.model_key, lattices.lattice_size, runs.temperature, runs.delta,
       runs.magnetization, runs.energy, runs.susceptibility, runs.heat_capacity,
       runs.binder_cumulant,
       CASE
           WHEN runs.model_key = 'ising' AND runs.temperature < models.reference_tc
           THEN power(1 - power(1 / sinh(2 * runs.coupling / runs.temperature), 4), 0.125)
           WHEN runs.model_key = 'ising' THEN 0
           ELSE NULL
       END AS onsager_magnetization,
       lab_pivot.lab_magnetization, lab_pivot.lab_energy,
       lab_pivot.lab_magnetization_std, lab_pivot.lab_energy_std,
       coalesce(lab_pivot.lab_measurement_count, 0)
FROM dds.fact_mc_runs runs
JOIN dds.dim_models models ON runs.model_key = models.model_key
JOIN dds.dim_lattices lattices ON runs.lattice_key = lattices.lattice_key
LEFT JOIN lab_pivot USING (run_id);
