"""HTTP client to the simulation-engine container."""

from uuid import UUID

import httpx

from app.core.config import settings


async def start_simulation(run_id: UUID, topology_id: UUID, params: dict) -> None:
    """Fire-and-forget POST to simulation engine."""
    async with httpx.AsyncClient(base_url=settings.simulation_engine_url, timeout=10.0) as client:
        await client.post(
            "/run",
            json={
                "run_id": str(run_id),
                "topology_id": str(topology_id),
                "parameters": params,
            },
        )
