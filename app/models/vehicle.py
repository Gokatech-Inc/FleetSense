import uuid
from datetime import datetime
from sqlalchemy import String, Float, DateTime, Integer, Text, func, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    vin: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    make: Mapped[str] = mapped_column(String, nullable=False)
    model: Mapped[str] = mapped_column(String, nullable=False)
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    vehicle_type: Mapped[str] = mapped_column(String, default="TRUCK")  # TRUCK, VAN, CAR, BUS
    mileage: Mapped[float] = mapped_column(Float, default=0.0)
    health_score: Mapped[float] = mapped_column(Float, default=100.0)
    status: Mapped[str] = mapped_column(String, default="ACTIVE")  # ACTIVE, MAINTENANCE, RETIRED
    driver_id: Mapped[str] = mapped_column(String, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    telemetry_events: Mapped[list["TelemetryEvent"]] = relationship("TelemetryEvent", back_populates="vehicle")
    maintenance_orders: Mapped[list["MaintenanceOrder"]] = relationship("MaintenanceOrder", back_populates="vehicle")


class TelemetryEvent(Base):
    __tablename__ = "telemetry_events"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    vehicle_id: Mapped[str] = mapped_column(String, ForeignKey("vehicles.id"), nullable=False)
    speed_kmh: Mapped[float] = mapped_column(Float)
    engine_temp_c: Mapped[float] = mapped_column(Float)
    rpm: Mapped[float] = mapped_column(Float)
    fuel_level_pct: Mapped[float] = mapped_column(Float)
    battery_voltage: Mapped[float] = mapped_column(Float, nullable=True)
    fault_codes: Mapped[str] = mapped_column(String, default="")
    is_anomaly: Mapped[bool] = mapped_column(default=False)
    anomaly_score: Mapped[float] = mapped_column(Float, default=0.0)
    recorded_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="telemetry_events")


class MaintenanceOrder(Base):
    __tablename__ = "maintenance_orders"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    vehicle_id: Mapped[str] = mapped_column(String, ForeignKey("vehicles.id"), nullable=False)
    component: Mapped[str] = mapped_column(String, nullable=False)  # ENGINE, BRAKES, TRANSMISSION, TIRES
    failure_probability: Mapped[float] = mapped_column(Float)
    days_to_failure: Mapped[int] = mapped_column(Integer)
    priority: Mapped[str] = mapped_column(String, default="MEDIUM")  # LOW, MEDIUM, HIGH, CRITICAL
    recommended_action: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="OPEN")  # OPEN, IN_PROGRESS, COMPLETED
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    vehicle: Mapped["Vehicle"] = relationship("Vehicle", back_populates="maintenance_orders")
