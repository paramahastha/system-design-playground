"""Load balancer — distributes requests across targets."""

from __future__ import annotations

from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class LoadBalancer(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "load-balancer", config)
        self.algorithm: str = config.get("algorithm", "round-robin")
        self._rr_index = 0
        self._total_forwarded = 0

    async def process(self, request: SimRequest) -> SimResult:
        # Balancer itself adds negligible latency
        self._total_forwarded += 1
        return SimResult(request_id=request.request_id, processing_time_ms=0.5)

    def get_utilization(self) -> float:
        return 0.0  # Balancer is a pass-through

    def get_metrics(self) -> dict[str, Any]:
        return {"totalForwarded": self._total_forwarded, "algorithm": self.algorithm}

    def reset(self) -> None:
        self._rr_index = 0
        self._total_forwarded = 0
