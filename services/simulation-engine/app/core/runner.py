"""Main simulation runner — manages simulation lifecycle."""

from __future__ import annotations

import asyncio
import json
import logging
from uuid import UUID

import redis.asyncio as aioredis

from app.core.config import settings

logger = logging.getLogger(__name__)


class SimulationRunner:
    """Manages running simulation tasks as background coroutines."""

    def __init__(self):
        self._tasks: dict[str, asyncio.Task] = {}
        self._stop_flags: dict[str, bool] = {}

    async def start(self, run_id: str, topology_id: str, params: dict) -> None:
        self._stop_flags[run_id] = False
        task = asyncio.create_task(self._run_loop(run_id, topology_id, params))
        self._tasks[run_id] = task

    def stop(self, run_id: str) -> None:
        self._stop_flags[run_id] = True

    def get_status(self, run_id: str) -> dict:
        task = self._tasks.get(run_id)
        if task is None:
            return {"run_id": run_id, "status": "not_found"}
        if task.done():
            return {"run_id": run_id, "status": "completed"}
        return {"run_id": run_id, "status": "running"}

    async def _run_loop(self, run_id: str, topology_id: str, params: dict) -> None:
        """Core tick loop — publish metrics to Redis each tick."""
        redis = aioredis.from_url(settings.redis_url, decode_responses=True)
        channel = f"sim:{run_id}:tick"

        duration = params.get("duration_seconds", 60)
        tick_count = duration * 10  # 100ms ticks

        try:
            for tick in range(tick_count):
                if self._stop_flags.get(run_id):
                    break

                # TODO: replace with real simulation logic from models/
                payload = {
                    "run_id": run_id,
                    "tick": tick,
                    "throughput": 0.0,
                    "avg_latency": 0.0,
                    "per_component": {},
                    "alerts": [],
                }

                await redis.publish(channel, json.dumps(payload))
                await asyncio.sleep(0.01)  # Virtual tick interval

            # Publish completion marker
            await redis.publish(channel, json.dumps({"run_id": run_id, "tick": -1, "complete": True}))

        except Exception:
            logger.exception("Simulation %s failed", run_id)
        finally:
            await redis.close()
            self._stop_flags.pop(run_id, None)
