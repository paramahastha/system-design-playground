"""Queue node — producer/consumer with backpressure."""

from __future__ import annotations

from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class QueueNode(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "queue", config)
        self.max_depth: int = config.get("maxDepth", 10000)
        self.consumer_count: int = config.get("consumerCount", 1)
        self.processing_time: float = config.get("processingTime", 100)
        self._depth = 0
        self._total_enqueued = 0

    async def process(self, request: SimRequest) -> SimResult:
        if self._depth >= self.max_depth:
            return SimResult(request_id=request.request_id, processing_time_ms=0, success=False, error="queue_full")
        self._depth += 1
        self._total_enqueued += 1
        latency = self.processing_time / max(self.consumer_count, 1)
        self._depth = max(self._depth - 1, 0)
        return SimResult(request_id=request.request_id, processing_time_ms=latency)

    def get_utilization(self) -> float:
        return self._depth / self.max_depth if self.max_depth else 0.0

    def get_metrics(self) -> dict[str, Any]:
        return {"depth": self._depth, "throughput": self._total_enqueued, "utilization": self.get_utilization()}

    def reset(self) -> None:
        self._depth = 0
        self._total_enqueued = 0
