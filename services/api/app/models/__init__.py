"""SQLAlchemy ORM models."""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID]      = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email: Mapped[str]         = mapped_column(String(255), unique=True, nullable=False)
    name: Mapped[str]          = mapped_column(String(255), nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    topologies: Mapped[list["Topology"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Topology(Base):
    __tablename__ = "topologies"

    id: Mapped[uuid.UUID]        = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID]   = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str]            = mapped_column(String(255), nullable=False)
    description: Mapped[str]     = mapped_column(Text, default="")
    canvas_state: Mapped[dict]   = mapped_column(JSONB, default=dict)
    version: Mapped[int]         = mapped_column(Integer, default=1)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    user: Mapped["User"]                    = relationship(back_populates="topologies")
    components: Mapped[list["Component"]]   = relationship(back_populates="topology", cascade="all, delete-orphan")
    connections: Mapped[list["Connection"]]  = relationship(back_populates="topology", cascade="all, delete-orphan")
    simulation_runs: Mapped[list["SimulationRun"]] = relationship(back_populates="topology", cascade="all, delete-orphan")


class Component(Base):
    __tablename__ = "components"

    id: Mapped[uuid.UUID]          = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topology_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("topologies.id", ondelete="CASCADE"), nullable=False)
    type: Mapped[str]              = mapped_column(String(100), nullable=False)
    label: Mapped[str]             = mapped_column(String(255), nullable=False)
    config: Mapped[dict]           = mapped_column(JSONB, default=dict)
    position: Mapped[dict]         = mapped_column(JSONB, default=lambda: {"x": 0, "y": 0})

    topology: Mapped["Topology"] = relationship(back_populates="components")


class Connection(Base):
    __tablename__ = "connections"

    id: Mapped[uuid.UUID]          = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topology_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("topologies.id", ondelete="CASCADE"), nullable=False)
    source_id: Mapped[uuid.UUID]   = mapped_column(UUID(as_uuid=True), ForeignKey("components.id", ondelete="CASCADE"), nullable=False)
    target_id: Mapped[uuid.UUID]   = mapped_column(UUID(as_uuid=True), ForeignKey("components.id", ondelete="CASCADE"), nullable=False)
    protocol: Mapped[str]          = mapped_column(String(50), default="HTTP")
    properties: Mapped[dict]       = mapped_column(JSONB, default=dict)

    topology: Mapped["Topology"] = relationship(back_populates="connections")


class SimulationRun(Base):
    __tablename__ = "simulation_runs"

    id: Mapped[uuid.UUID]          = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    topology_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("topologies.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[str]            = mapped_column(Enum("pending", "running", "completed", "failed", name="simulation_status"), default="pending")
    parameters: Mapped[dict]       = mapped_column(JSONB, default=dict)
    results: Mapped[dict]          = mapped_column(JSONB, default=dict)
    started_at: Mapped[datetime | None]  = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    topology: Mapped["Topology"] = relationship(back_populates="simulation_runs")


class ComponentTemplate(Base):
    __tablename__ = "component_templates"

    id: Mapped[uuid.UUID]      = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    type: Mapped[str]          = mapped_column(String(100), unique=True, nullable=False)
    category: Mapped[str]      = mapped_column(String(50), nullable=False)
    display_name: Mapped[str]  = mapped_column(String(255), nullable=False)
    icon: Mapped[str]          = mapped_column(String(100), default="box")
    default_config: Mapped[dict] = mapped_column(JSONB, default=dict)
    config_schema: Mapped[dict]  = mapped_column(JSONB, default=dict)
    metrics_schema: Mapped[dict] = mapped_column(JSONB, default=dict)
