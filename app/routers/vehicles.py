from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.vehicle import Vehicle
from app.models.user import User
from app.schemas.vehicle import VehicleCreate, VehicleOut
from app.core.dependencies import get_current_user, require_admin

router = APIRouter(prefix="/api/v1/vehicles", tags=["vehicles"])


@router.post("", response_model=VehicleOut, status_code=201)
async def register_vehicle(
    data: VehicleCreate,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(require_admin),
):
    result = await db.execute(select(Vehicle).where(Vehicle.vin == data.vin))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="VIN already registered")
    vehicle = Vehicle(**data.model_dump())
    db.add(vehicle)
    await db.commit()
    await db.refresh(vehicle)
    return vehicle


@router.get("", response_model=list[VehicleOut])
async def list_vehicles(
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Vehicle).order_by(Vehicle.health_score.asc()))
    return result.scalars().all()


@router.get("/{vehicle_id}/health")
async def vehicle_health(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    result = await db.execute(select(Vehicle).where(Vehicle.id == vehicle_id))
    vehicle = result.scalar_one_or_none()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return {
        "vehicle_id": vehicle_id,
        "health_score": vehicle.health_score,
        "status": vehicle.status,
        "mileage": vehicle.mileage,
    }


@router.get("/{vehicle_id}/driver-score")
async def driver_score(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    from app.services.telemetry_service import compute_driver_score
    try:
        return await compute_driver_score(vehicle_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
