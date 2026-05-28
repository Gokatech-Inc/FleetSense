from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.models.vehicle import Vehicle, TelemetryEvent
from app.services.predictive_maintenance_service import _isolation_forest_score


ANOMALY_THRESHOLD = 25.0


async def ingest_telemetry(vehicle_id: str, data: dict, db: AsyncSession) -> TelemetryEvent:
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise ValueError(f"Vehicle {vehicle_id} not found")

    # Fetch recent events for anomaly context
    recent = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.vehicle_id == vehicle_id)
        .order_by(TelemetryEvent.recorded_at.desc())
        .limit(20)
    )
    recent_events = recent.scalars().all()

    # Single-event anomaly check
    anomaly_score = 0.0
    if data.get("engine_temp_c", 0) > 110:
        anomaly_score += 40.0
    if data.get("rpm", 0) > 5800:
        anomaly_score += 20.0
    if data.get("fuel_level_pct", 100) < 5:
        anomaly_score += 15.0
    if data.get("fault_codes", ""):
        anomaly_score += 25.0

    event = TelemetryEvent(
        vehicle_id=vehicle_id,
        speed_kmh=data["speed_kmh"],
        engine_temp_c=data["engine_temp_c"],
        rpm=data["rpm"],
        fuel_level_pct=data["fuel_level_pct"],
        battery_voltage=data.get("battery_voltage"),
        fault_codes=data.get("fault_codes", ""),
        is_anomaly=anomaly_score >= ANOMALY_THRESHOLD,
        anomaly_score=round(min(anomaly_score, 100.0), 2),
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)
    return event


async def compute_driver_score(vehicle_id: str, db: AsyncSession) -> dict:
    events_result = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.vehicle_id == vehicle_id)
        .order_by(TelemetryEvent.recorded_at.desc())
        .limit(200)
    )
    events = events_result.scalars().all()

    if not events:
        return {
            "vehicle_id": vehicle_id,
            "overall_score": 100.0,
            "hard_braking_events": 0,
            "rapid_acceleration_events": 0,
            "speeding_events": 0,
            "idle_pct": 0.0,
            "assessment": "Insufficient data",
        }

    speeds = [e.speed_kmh for e in events]
    rpms = [e.rpm for e in events]

    hard_braking = sum(1 for i in range(1, len(speeds)) if speeds[i - 1] - speeds[i] > 30)
    rapid_accel = sum(1 for i in range(1, len(speeds)) if speeds[i] - speeds[i - 1] > 25)
    speeding = sum(1 for s in speeds if s > 120)
    idle_count = sum(1 for s in speeds if s < 5)
    idle_pct = round(idle_count / len(events) * 100, 1)

    total = len(events)
    score = 100.0
    score -= (hard_braking / total) * 30
    score -= (rapid_accel / total) * 20
    score -= (speeding / total) * 25
    score -= max(0, idle_pct - 15) * 0.5
    score = round(max(0.0, score), 1)

    if score >= 85:
        assessment = "Excellent driver — minimal risk events"
    elif score >= 70:
        assessment = "Good driver — minor coaching recommended"
    elif score >= 55:
        assessment = "Average driver — review braking and speed patterns"
    else:
        assessment = "High-risk driver — immediate coaching required"

    return {
        "vehicle_id": vehicle_id,
        "overall_score": score,
        "hard_braking_events": hard_braking,
        "rapid_acceleration_events": rapid_accel,
        "speeding_events": speeding,
        "idle_pct": idle_pct,
        "assessment": assessment,
    }
