"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes import auth, components, simulations, topologies
from app.ws import simulation_relay

app = FastAPI(
    title="System Design Playground API",
    version="0.1.0",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

# ── CORS (passthrough from nginx, but useful for local dev) ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routes ────────────────────────────────────────────────────
app.include_router(auth.router,         prefix="/api/auth",        tags=["auth"])
app.include_router(topologies.router,   prefix="/api/topologies",  tags=["topologies"])
app.include_router(simulations.router,  prefix="/api/simulations", tags=["simulations"])
app.include_router(components.router,   prefix="/api/components",  tags=["components"])

# ── WebSocket ─────────────────────────────────────────────────
app.include_router(simulation_relay.router)


@app.get("/health")
async def health_check():
    return {"status": "ok"}
