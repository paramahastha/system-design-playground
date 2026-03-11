"""Database node — connection-pool based latency model."""

from __future__ import annotations

from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class DatabaseNode(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "database", config)
        self.max_connections: int = config.get("maxConnections", 100)
        self.read_latency: float = config.get("readLatency", 10)
        self.write_latency: float = config.get("writeLatency", 25)
        self._active_connections = 0
        self._total_queries = 0

    async def process(self, request: SimRequest) -> SimResult:
        self._active_connections += 1
        if self._active_connections > self.max_connections:
            self._active_connections -= 1
            return SimResult(request_id=request.request_id, processing_time_ms=0, success=False, error="connection_pool_exhausted")
        is_write = request.payload.get("write", False)
        latency = self.write_latency if is_write else self.read_latency
        latency *= 1 + (self._active_connections / self.max_connections)
        self._active_connections -= 1
        self._total_queries += 1
        return SimResult(request_id=request.request_id, processing_time_ms=latency)

    def get_utilization(self) -> float:
        return self._active_connections / self.max_connections if self.max_connections else 0.0

    def get_metrics(self) -> dict[str, Any]:
        return {"activeConnections": self._active_connections, "utilization": self.get_utilization(), "totalQueries": self._total_queries}

    def reset(self) -> None:
        self._active_connections = 0
        self._total_queries = 0
