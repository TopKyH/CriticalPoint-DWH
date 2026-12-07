DELETE FROM dds.fact_lab_sensors;
DELETE FROM dds.fact_mc_sweeps;
DELETE FROM dds.fact_mc_runs;
DELETE FROM dds.dim_lattices;
DELETE FROM dds.dim_models;

INSERT INTO dds.dim_models
SELECT model, model,
       CASE model WHEN 'ising' THEN '-1,+1' ELSE '-1,0,+1' END,
       2,
       CASE model WHEN 'ising' THEN 2.269185314213 ELSE NULL END
FROM staging.clean_simulation_runs
GROUP BY model;

INSERT INTO dds.dim_lattices
SELECT 'L' || CAST(lattice_size AS VARCHAR), lattice_size, 2,
       lattice_size * lattice_size, 'periodic'
FROM staging.clean_simulation_runs
GROUP BY lattice_size;
