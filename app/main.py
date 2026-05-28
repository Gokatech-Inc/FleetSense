from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import init_db
from app.routers import auth, vehicles, telemetry, maintenance


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="FleetSense",
    description="IoT Fleet Management & Predictive Maintenance Platform",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(vehicles.router)
app.include_router(telemetry.router)
app.include_router(maintenance.router)


@app.get("/health")
async def health():
    return {"status": "healthy", "service": "FleetSense"}
