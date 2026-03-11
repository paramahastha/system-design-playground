"""Service node — processes requests with configurable latency."""

from __future__ import annotations

import random
from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class ServiceNode(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "service", config)
        self.base_latency: float = config.get("latency", 50)
        self.error_rate: float = config.get("errorRate", 0.001)
        self.replicas: int = config.get("replicas", 1)
        self._active_requests = 0
        self._total_processed = 0

    async def process(self, request: SimRequest) -> SimResult:
        self._active_requests += 1
        latency = self.base_latency * (1 + self._active_requests / (self.replicas * 10))
        success = random.random() > self.error_rate
        self._active_requests -= 1
        self._total_processed += 1
        return SimResult(request_id=request.request_id, processing_time_ms=latency, success=success)

    def get_utilization(self) -> float:
        max_capacity = self.replicas * 100
        return min(self._active_requests / max_capacity, 1.0) if max_capacity > 0 else 0.0

    def get_metrics(self) -> dict[str, Any]:
        return {"throughput": self._total_processed, "utilization": self.get_utilization(), "latency": self.base_latency}

    def reset(self) -> None:
        self._active_requests = 0
        self._total_processed = 0
