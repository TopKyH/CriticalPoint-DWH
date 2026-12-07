INSERT INTO marts.mart_plan_fact_errors
SELECT run_id, model, lattice_size, temperature, 'mc_vs_onsager', 'magnetization',
       magnetization, onsager_magnetization,
       magnetization - onsager_magnetization,
       abs(magnetization - onsager_magnetization),
       power(magnetization - onsager_magnetization, 2)
FROM marts.mart_thermodynamics
WHERE onsager_magnetization IS NOT NULL;

INSERT INTO marts.mart_plan_fact_errors
SELECT run_id, model, lattice_size, temperature, 'lab_vs_mc', 'magnetization',
       lab_magnetization, magnetization, lab_magnetization - magnetization,
       abs(lab_magnetization - magnetization), power(lab_magnetization - magnetization, 2)
FROM marts.mart_thermodynamics
WHERE lab_magnetization IS NOT NULL;

INSERT INTO marts.mart_plan_fact_errors
SELECT run_id, model, lattice_size, temperature, 'lab_vs_mc', 'energy',
       lab_energy, energy, lab_energy - energy,
       abs(lab_energy - energy), power(lab_energy - energy, 2)
FROM marts.mart_thermodynamics
WHERE lab_energy IS NOT NULL;

INSERT INTO marts.mart_plan_fact_errors
SELECT run_id, model, lattice_size, temperature, 'lab_vs_onsager', 'magnetization',
       lab_magnetization, onsager_magnetization, lab_magnetization - onsager_magnetization,
       abs(lab_magnetization - onsager_magnetization),
       power(lab_magnetization - onsager_magnetization, 2)
FROM marts.mart_thermodynamics
WHERE lab_magnetization IS NOT NULL AND onsager_magnetization IS NOT NULL;

WITH moments AS (
    SELECT model, comparison, observable, count(*) AS n_points,
           sqrt(avg(squared_error)) AS rmse,
           avg(error) AS bias,
           sum(squared_error) AS residual_sum,
           avg(actual) AS actual_mean
    FROM marts.mart_plan_fact_errors
    GROUP BY model, comparison, observable
), totals AS (
    SELECT errors.model, errors.comparison, errors.observable,
           sum(power(errors.actual - moments.actual_mean, 2)) AS total_sum
    FROM marts.mart_plan_fact_errors errors
    JOIN moments USING (model, comparison, observable)
    GROUP BY errors.model, errors.comparison, errors.observable
)
INSERT INTO marts.mart_plan_fact_metrics
SELECT moments.model, moments.comparison, moments.observable, moments.n_points,
       moments.rmse, 1 - moments.residual_sum / nullif(totals.total_sum, 0),
       moments.bias, CURRENT_TIMESTAMP
FROM moments
JOIN totals USING (model, comparison, observable);
