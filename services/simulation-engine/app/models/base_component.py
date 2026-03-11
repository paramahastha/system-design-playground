"""Abstract base class for all simulatable infrastructure components."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class SimRequest:
    request_id: str
    source_component: str
    timestamp_ms: int
    payload: dict = field(default_factory=dict)


@dataclass
class SimResult:
    request_id: str
    processing_time_ms: float
    success: bool = True
    error: str | None = None


class BaseComponent(ABC):
    """Every infrastructure component model must extend this class."""

    def __init__(self, component_id: str, component_type: str, config: dict[str, Any]):
        self.component_id = component_id
        self.component_type = component_type
        self.config = config

    @abstractmethod
    async def process(self, request: SimRequest) -> SimResult:
        """Process an incoming request. Return result with latency."""
        ...

    @abstractmethod
    def get_utilization(self) -> float:
        """Return current utilization as 0.0 – 1.0."""
        ...

    @abstractmethod
    def get_metrics(self) -> dict[str, Any]:
        """Return a metrics snapshot for the current tick."""
        ...

    @abstractmethod
    def reset(self) -> None:
        """Reset internal state between simulation runs."""
        ...
