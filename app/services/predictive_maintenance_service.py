import random
import math
from datetime import datetime
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.vehicle import Vehicle, TelemetryEvent, MaintenanceOrder


COMPONENT_THRESHOLDS = {
    "ENGINE": {"temp_warn": 105, "temp_critical": 115, "rpm_warn": 5500},
    "BRAKES": {"speed_change_warn": 40},
    "TRANSMISSION": {"rpm_fluctuation_warn": 800},
    "TIRES": {"speed_warn": 140},
}


def _isolation_forest_score(events: List[TelemetryEvent]) -> float:
    """Simulate IsolationForest anomaly score — higher means more anomalous."""
    if not events:
        return 0.0

    temps = [e.engine_temp_c for e in events]
    rpms = [e.rpm for e in events]
    speeds = [e.speed_kmh for e in events]

    mean_temp = sum(temps) / len(temps)
    mean_rpm = sum(rpms) / len(rpms)
    max_speed = max(speeds)

    score = 0.0
    if mean_temp > 100:
        score += (mean_temp - 100) * 0.5
    if mean_rpm > 4500:
        score += (mean_rpm - 4500) * 0.005
    if max_speed > 120:
        score += (max_speed - 120) * 0.3

    fault_count = sum(1 for e in events if e.fault_codes)
    score += fault_count * 5.0

    return min(score, 100.0)


def _random_forest_predict(vehicle: Vehicle, events: List[TelemetryEvent]) -> dict:
    """Simulate Random Forest component failure prediction."""
    iso_score = _isolation_forest_score(events)
    age_factor = max(0, (2024 - vehicle.year) / 15.0)
    mileage_factor = min(1.0, vehicle.mileage / 300000)

    predictions = {}

    # Engine
    temp_events = [e for e in events if e.engine_temp_c > 100]
    engine_prob = min(1.0, (iso_score / 100) * 0.5 + age_factor * 0.3 + len(temp_events) / max(len(events), 1) * 0.2)
    engine_days = max(5, int((1 - engine_prob) * 60))
    predictions["ENGINE"] = {"probability": round(engine_prob, 3), "days_to_failure": engine_days}

    # Brakes
    brake_prob = min(1.0, mileage_factor * 0.6 + age_factor * 0.2 + iso_score / 500)
    brake_days = max(7, int((1 - brake_prob) * 90))
    predictions["BRAKES"] = {"probability": round(brake_prob, 3), "days_to_failure": brake_days}

    # Transmission
    high_rpm = [e for e in events if e.rpm > 5000]
    trans_prob = min(1.0, len(high_rpm) / max(len(events), 1) * 0.4 + age_factor * 0.3 + mileage_factor * 0.3)
    trans_days = max(10, int((1 - trans_prob) * 120))
    predictions["TRANSMISSION"] = {"probability": round(trans_prob, 3), "days_to_failure": trans_days}

    # Tires
    tire_prob = min(1.0, mileage_factor * 0.7 + age_factor * 0.1 + iso_score / 600)
    tire_days = max(3, int((1 - tire_prob) * 45))
    predictions["TIRES"] = {"probability": round(tire_prob, 3), "days_to_failure": tire_days}

    return predictions


def _priority_from_prob(prob: float, days: int) -> str:
    if prob >= 0.8 or days <= 7:
        return "CRITICAL"
    if prob >= 0.6 or days <= 14:
        return "HIGH"
    if prob >= 0.4:
        return "MEDIUM"
    return "LOW"


def _action_text(component: str, prob: float, days: int) -> str:
    actions = {
        "ENGINE": f"Inspect engine cooling system and oil levels. Schedule full engine diagnostic within {days} days.",
        "BRAKES": f"Inspect brake pads, rotors, and fluid. Service brake system within {days} days.",
        "TRANSMISSION": f"Check transmission fluid and filter. Schedule transmission service within {days} days.",
        "TIRES": f"Inspect tire tread depth and pressure. Replace tires within {days} days.",
    }
    return actions.get(component, f"Inspect {component} within {days} days.")


async def run_failure_prediction(vehicle_id: str, db: AsyncSession) -> list:
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise ValueError(f"Vehicle {vehicle_id} not found")

    events_result = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.vehicle_id == vehicle_id)
        .order_by(TelemetryEvent.recorded_at.desc())
        .limit(100)
    )
    events = events_result.scalars().all()

    predictions = _random_forest_predict(vehicle, events)
    orders = []

    for component, pred in predictions.items():
        if pred["probability"] >= 0.3:
            order = MaintenanceOrder(
                vehicle_id=vehicle_id,
                component=component,
                failure_probability=pred["probability"],
                days_to_failure=pred["days_to_failure"],
                priority=_priority_from_prob(pred["probability"], pred["days_to_failure"]),
                recommended_action=_action_text(component, pred["probability"], pred["days_to_failure"]),
            )
            db.add(order)
            orders.append(order)

    if orders:
        health_penalty = sum(o.failure_probability * 10 for o in orders)
        vehicle.health_score = max(0.0, 100.0 - health_penalty)

    await db.commit()
    for o in orders:
        await db.refresh(o)
    return orders
