"""Topology CRUD routes."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.core.security import get_current_user_id
from app.models import Topology

router = APIRouter()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_topology(
    name: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    topology = Topology(name=name, user_id=UUID(user_id))
    db.add(topology)
    await db.commit()
    await db.refresh(topology)
    return {"id": topology.id, "name": topology.name, "version": topology.version}


@router.get("/{topology_id}")
async def get_topology(
    topology_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Topology)
        .where(Topology.id == topology_id, Topology.user_id == UUID(user_id))
        .options(selectinload(Topology.components), selectinload(Topology.connections))
    )
    topology = result.scalar_one_or_none()
    if not topology:
        raise HTTPException(status_code=404, detail="Topology not found")
    return topology


@router.delete("/{topology_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_topology(
    topology_id: UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Topology).where(Topology.id == topology_id, Topology.user_id == UUID(user_id))
    )
    topology = result.scalar_one_or_none()
    if not topology:
        raise HTTPException(status_code=404, detail="Topology not found")
    await db.delete(topology)
    await db.commit()
