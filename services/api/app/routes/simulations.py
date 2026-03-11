"""Simulation routes — start / status / results."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models import SimulationRun, Topology
from app.services.engine_client import start_simulation

router = APIRouter()


@router.post("/")
async def create_simulation(
    topology_id: UUID,
    duration_seconds: int = 60,
    requests_per_second: int = 100,
    concurrency: int = 10,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    # Verify topology ownership
    result = await db.execute(
        select(Topology).where(Topology.id == topology_id, Topology.user_id == UUID(user_id))
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Topology not found")

    params = {"duration_seconds": duration_seconds, "requests_per_second": requests_per_second, "concurrency": concurrency}
    run = SimulationRun(topology_id=topology_id, parameters=params)
    db.add(run)
    await db.commit()
    await db.refresh(run)

    # Delegate to simulation engine container
    await start_simulation(run_id=run.id, topology_id=topology_id, params=params)

    return {"id": run.id, "status": run.status}


@router.get("/{run_id}")
async def get_simulation(
    run_id: UUID,
    _user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(SimulationRun).where(SimulationRun.id == run_id))
    run = result.scalar_one_or_none()
    if not run:
        raise HTTPException(status_code=404, detail="Simulation run not found")
    return run
