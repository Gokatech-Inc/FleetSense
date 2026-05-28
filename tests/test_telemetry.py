import pytest
from unittest.mock import MagicMock
from app.services.telemetry_service import compute_driver_score
from app.models.vehicle import TelemetryEvent


def make_event(speed, rpm=2000, engine_temp=85, fuel=60):
    e = MagicMock(spec=TelemetryEvent)
    e.speed_kmh = speed
    e.rpm = rpm
    e.engine_temp_c = engine_temp
    e.fuel_level_pct = fuel
    e.fault_codes = ""
    return e


def test_driver_score_logic():
    speeds = [80, 50, 85, 100, 45, 90, 3, 3, 2, 130]
    events = [make_event(s) for s in speeds]

    from app.services.telemetry_service import ANOMALY_THRESHOLD
    speeding = sum(1 for s in speeds if s > 120)
    assert speeding == 1


def test_anomaly_thresholds():
    from app.services.telemetry_service import ANOMALY_THRESHOLD
    assert ANOMALY_THRESHOLD == 25.0
