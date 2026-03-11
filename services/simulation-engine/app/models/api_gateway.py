"""API Gateway — rate-limiting model."""

from __future__ import annotations

from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class APIGateway(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "api-gateway", config)
        self.rate_limit: int = config.get("rateLimit", 1000)
        self._request_count = 0

    async def process(self, request: SimRequest) -> SimResult:
        self._request_count += 1
        if self._request_count > self.rate_limit:
            return SimResult(request_id=request.request_id, processing_time_ms=1, success=False, error="rate_limited")
        return SimResult(request_id=request.request_id, processing_time_ms=2.0)

    def get_utilization(self) -> float:
        return min(self._request_count / self.rate_limit, 1.0) if self.rate_limit else 0.0

    def get_metrics(self) -> dict[str, Any]:
        return {"throughput": self._request_count, "utilization": self.get_utilization()}

    def reset(self) -> None:
        self._request_count = 0
