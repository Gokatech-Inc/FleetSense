from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class VehicleCreate(BaseModel):
    vin: str
    make: str
    model: str
    year: int
    vehicle_type: str = "TRUCK"


class TelemetryCreate(BaseModel):
    speed_kmh: float
    engine_temp_c: float
    rpm: float
    fuel_level_pct: float
    battery_voltage: Optional[float] = None
    fault_codes: str = ""


class VehicleOut(BaseModel):
    id: str
    vin: str
    make: str
    model: str
    year: int
    health_score: float
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class TelemetryOut(BaseModel):
    id: str
    vehicle_id: str
    speed_kmh: float
    engine_temp_c: float
    rpm: float
    fuel_level_pct: float
    is_anomaly: bool
    anomaly_score: float
    recorded_at: datetime

    class Config:
        from_attributes = True


class MaintenanceOrderOut(BaseModel):
    id: str
    vehicle_id: str
    component: str
    failure_probability: float
    days_to_failure: int
    priority: str
    recommended_action: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class DriverScoreOut(BaseModel):
    vehicle_id: str
    overall_score: float
    hard_braking_events: int
    rapid_acceleration_events: int
    speeding_events: int
    idle_pct: float
    assessment: str
