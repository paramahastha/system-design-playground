"""Shared Pydantic models used across api and simulation-engine."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


# ── Enums ─────────────────────────────────────────────────────

class ComponentCategory(str, Enum):
    COMPUTE = "compute"
    STORAGE = "storage"
    MESSAGING = "messaging"


class SimulationStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class Protocol(str, Enum):
    HTTP = "HTTP"
    GRPC = "gRPC"
    TCP = "TCP"
    AMQP = "AMQP"


# ── Component ─────────────────────────────────────────────────

class Position(BaseModel):
    x: float = 0.0
    y: float = 0.0


class ComponentBase(BaseModel):
    type: str
    label: str
    config: dict[str, Any] = Field(default_factory=dict)
    position: Position = Field(default_factory=Position)


class ComponentRead(ComponentBase):
    id: UUID
    topology_id: UUID


# ── Connection ────────────────────────────────────────────────

class ConnectionBase(BaseModel):
    source_id: UUID
    target_id: UUID
    protocol: Protocol = Protocol.HTTP
    properties: dict[str, Any] = Field(default_factory=dict)


class ConnectionRead(ConnectionBase):
    id: UUID
    topology_id: UUID


# ── Topology ──────────────────────────────────────────────────

class TopologyBase(BaseModel):
    name: str
    description: str = ""


class TopologyCreate(TopologyBase):
    components: list[ComponentBase] = Field(default_factory=list)
    connections: list[ConnectionBase] = Field(default_factory=list)
    canvas_state: dict[str, Any] = Field(default_factory=dict)


class TopologyRead(TopologyBase):
    id: UUID
    user_id: UUID
    version: int
    canvas_state: dict[str, Any]
    components: list[ComponentRead] = Field(default_factory=list)
    connections: list[ConnectionRead] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


# ── Simulation ────────────────────────────────────────────────

class SimulationParams(BaseModel):
    duration_seconds: int = 60
    requests_per_second: int = 100
    concurrency: int = 10


class SimulationCreate(BaseModel):
    topology_id: UUID
    parameters: SimulationParams = Field(default_factory=SimulationParams)


class SimulationRunRead(BaseModel):
    id: UUID
    topology_id: UUID
    status: SimulationStatus
    parameters: dict[str, Any]
    results: dict[str, Any]
    started_at: datetime | None
    finished_at: datetime | None


# ── Simulation Tick (streamed via WebSocket / Redis pub/sub) ──

class BottleneckAlert(BaseModel):
    component_id: UUID
    severity: str           # "warning" | "critical"
    signal: str             # "high_utilization" | "saturation" | "queue_buildup" ...
    value: float


class ComponentMetrics(BaseModel):
    throughput: float = 0.0
    latency: float = 0.0
    utilization: float = 0.0
    error_rate: float = 0.0
    queue_depth: int = 0


class TickPayload(BaseModel):
    run_id: UUID
    tick: int
    throughput: float
    avg_latency: float
    per_component: dict[str, ComponentMetrics] = Field(default_factory=dict)
    alerts: list[BottleneckAlert] = Field(default_factory=list)
