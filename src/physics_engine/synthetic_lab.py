from __future__ import annotations

import numpy as np
import pandas as pd

MEASUREMENT_SENSORS = {
    "magnetization": "magnetometer",
    "energy": "calorimeter",
}


def generate_lab_measurements(
    summaries: pd.DataFrame,
    *,
    seed: int = 1,
    repetitions: int = 3,
    relative_noise: float = 0.02,
    absolute_noise: float = 0.005,
    missing_fraction: float = 0.02,
    duplicate_fraction: float = 0.01,
    drift_per_run: float = 0.001,
) -> pd.DataFrame:
    if repetitions < 1:
        raise ValueError("repetitions must be positive")
    if min(relative_noise, absolute_noise) < 0.0:
        raise ValueError("noise scales must be non-negative")
    if not 0.0 <= missing_fraction < 1.0 or not 0.0 <= duplicate_fraction < 1.0:
        raise ValueError("missing and duplicate fractions must be in [0, 1)")
    required = {"run_id", "model", "lattice_size", "temperature", *MEASUREMENT_SENSORS}
    missing_columns = required.difference(summaries.columns)
    if missing_columns:
        raise ValueError(f"missing summary columns: {sorted(missing_columns)}")

    rng = np.random.default_rng(seed)
    rows: list[dict[str, object]] = []
    started_at = pd.Timestamp("2026-01-01T00:00:00Z")
    for run_index, summary in enumerate(summaries.itertuples(index=False)):
        for measurement, sensor in MEASUREMENT_SENSORS.items():
            clean_value = float(getattr(summary, measurement))
            for repetition in range(repetitions):
                record_id = f"lab-{summary.run_id}-{measurement}-{repetition}"
                noise_scale = absolute_noise + relative_noise * abs(clean_value)
                value = clean_value + drift_per_run * run_index + rng.normal(0.0, noise_scale)
                if rng.random() < missing_fraction:
                    value = np.nan
                row = {
                    "lab_record_id": record_id,
                    "run_id": summary.run_id,
                    "model": summary.model,
                    "lattice_size": int(summary.lattice_size),
                    "temperature": float(summary.temperature),
                    "repetition": repetition,
                    "sensor_id": f"{sensor.upper()}-{repetition % 2 + 1:02d}",
                    "measurement_type": measurement,
                    "value": value,
                    "measured_at": started_at
                    + pd.Timedelta(minutes=run_index * repetitions + repetition),
                }
                rows.append(row)
                if rng.random() < duplicate_fraction:
                    rows.append(row.copy())
    return pd.DataFrame(rows)
