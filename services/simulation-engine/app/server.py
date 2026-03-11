"""Simulation Engine — internal HTTP server.

NOT exposed to browsers. Only reachable by the API container.
"""

from fastapi import FastAPI
from pydantic import BaseModel

from app.core.runner import SimulationRunner

app = FastAPI(title="Simulation Engine", docs_url=None, redoc_url=None)

runner = SimulationRunner()


class RunRequest(BaseModel):
    run_id: str
    topology_id: str
    parameters: dict


@app.post("/run")
async def start_run(req: RunRequest):
    """Accept a simulation job from the API container."""
    await runner.start(run_id=req.run_id, topology_id=req.topology_id, params=req.parameters)
    return {"status": "accepted", "run_id": req.run_id}


@app.post("/stop/{run_id}")
async def stop_run(run_id: str):
    runner.stop(run_id)
    return {"status": "stopped", "run_id": run_id}


@app.get("/status/{run_id}")
async def run_status(run_id: str):
    return runner.get_status(run_id)


@app.get("/health")
async def health():
    return {"status": "ok"}
