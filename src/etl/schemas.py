from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ModelName = Literal["ising", "blume-capel"]


class SimulationRunContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    model: ModelName
    lattice_size: int = Field(ge=2)
    temperature: float = Field(gt=0.0)
    delta: float = Field(ge=0.0)
    field: float
    coupling: float = Field(gt=0.0)
    seed: int
    n_samples: int = Field(gt=0)
    magnetization: float = Field(ge=0.0, le=1.0)
    signed_magnetization: float = Field(ge=-1.0, le=1.0)
    energy: float
    susceptibility: float = Field(ge=0.0)
    heat_capacity: float = Field(ge=0.0)
    binder_cumulant: float | None


class SweepContract(BaseModel):
    run_id: str
    sweep_index: int = Field(ge=0)
    magnetization: float = Field(ge=-1.0, le=1.0)
    energy: float


class LabMeasurementContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lab_record_id: str
    run_id: str
    model: ModelName
    lattice_size: int = Field(ge=2)
    temperature: float = Field(gt=0.0)
    repetition: int = Field(ge=0)
    sensor_id: str
    measurement_type: Literal["magnetization", "energy"]
    value: float | None
    measured_at: datetime
