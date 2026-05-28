from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.vehicle import TelemetryEvent
from app.models.user import User
from app.schemas.vehicle import TelemetryCreate, TelemetryOut
from app.core.dependencies import get_current_user
from app.services.telemetry_service import ingest_telemetry

router = APIRouter(prefix="/api/v1/telemetry", tags=["telemetry"])


@router.post("/{vehicle_id}", response_model=TelemetryOut, status_code=201)
async def post_telemetry(
    vehicle_id: str,
    data: TelemetryCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        return await ingest_telemetry(vehicle_id, data.model_dump(), db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/{vehicle_id}", response_model=list[TelemetryOut])
async def get_telemetry(
    vehicle_id: str,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(
        select(TelemetryEvent)
        .where(TelemetryEvent.vehicle_id == vehicle_id)
        .order_by(TelemetryEvent.recorded_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
