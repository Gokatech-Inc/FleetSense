from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.vehicle import MaintenanceOrder
from app.models.user import User
from app.schemas.vehicle import MaintenanceOrderOut
from app.core.dependencies import get_current_user
from app.services.predictive_maintenance_service import run_failure_prediction

router = APIRouter(prefix="/api/v1/maintenance", tags=["maintenance"])


@router.post("/predict/{vehicle_id}", response_model=list[MaintenanceOrderOut])
async def predict_failures(
    vehicle_id: str,
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    try:
        return await run_failure_prediction(vehicle_id, db)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/work-orders", response_model=list[MaintenanceOrderOut])
async def list_work_orders(
    priority: str = None,
    status: str = "OPEN",
    db: AsyncSession = Depends(get_db),
    _: User = Depends(get_current_user),
):
    query = select(MaintenanceOrder).where(MaintenanceOrder.status == status)
    if priority:
        query = query.where(MaintenanceOrder.priority == priority)
    result = await db.execute(query.order_by(MaintenanceOrder.failure_probability.desc()))
    return result.scalars().all()
