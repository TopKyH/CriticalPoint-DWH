from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, Field, model_validator


class DatabaseConfig(BaseModel):
    url: str | None = None
    duckdb_path: Path = Path("data/criticalpoint.duckdb")


class ModelConfig(BaseModel):
    name: str
    lattice_sizes: list[int] = Field(min_length=1)
    temperatures: list[float] = Field(min_length=1)
    delta: float = Field(ge=0.0)
    field: float = 0.0

    @model_validator(mode="after")
    def validate_model(self) -> ModelConfig:
        if self.name not in {"ising", "blume-capel"}:
            raise ValueError("model name must be ising or blume-capel")
        if min(self.lattice_sizes) < 2 or min(self.temperatures) <= 0:
            raise ValueError("lattice sizes and temperatures must be positive")
        return self


class SimulationConfig(BaseModel):
    models: list[ModelConfig]
    thermalization_sweeps: int = Field(gt=0)
    measurement_sweeps: int = Field(gt=0)
    thinning: int = Field(gt=0)

    @model_validator(mode="after")
    def validate_thinning(self) -> SimulationConfig:
        if self.measurement_sweeps % self.thinning:
            raise ValueError("measurement_sweeps must be divisible by thinning")
        return self


class LabConfig(BaseModel):
    repetitions: int = Field(gt=0)
    relative_noise: float = Field(ge=0.0)
    absolute_noise: float = Field(ge=0.0)
    missing_fraction: float = Field(ge=0.0, lt=1.0)
    duplicate_fraction: float = Field(ge=0.0, lt=1.0)
    drift_per_run: float = 0.0


class AnalysisConfig(BaseModel):
    bootstrap_samples: int = Field(gt=0)
    bootstrap_confidence: float = Field(gt=0.0, lt=1.0)
    min_block_length: int = Field(gt=0)


class ExperimentConfig(BaseModel):
    project: str
    seed: int
    database: DatabaseConfig
    simulation: SimulationConfig
    lab: LabConfig
    analysis: AnalysisConfig


def load_config(path: str | Path = "configs/experiment.yaml") -> ExperimentConfig:
    with Path(path).open(encoding="utf-8") as handle:
        return ExperimentConfig.model_validate(yaml.safe_load(handle))
