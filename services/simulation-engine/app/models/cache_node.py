"""Cache node — hit/miss ratio model."""

from __future__ import annotations

import random
from typing import Any

from app.models.base_component import BaseComponent, SimRequest, SimResult


class CacheNode(BaseComponent):
    def __init__(self, component_id: str, config: dict[str, Any]):
        super().__init__(component_id, "cache", config)
        self.hit_rate: float = config.get("hitRate", 0.85)
        self.hit_latency: float = 1.0    # ms
        self.miss_latency: float = 0.5   # ms (just the cache lookup overhead)
        self._hits = 0
        self._misses = 0

    async def process(self, request: SimRequest) -> SimResult:
        if random.random() < self.hit_rate:
            self._hits += 1
            return SimResult(request_id=request.request_id, processing_time_ms=self.hit_latency)
        self._misses += 1
        return SimResult(request_id=request.request_id, processing_time_ms=self.miss_latency,
                         success=True, error="cache_miss")

    def get_utilization(self) -> float:
        total = self._hits + self._misses
        return (self._misses / total) if total > 0 else 0.0

    def get_metrics(self) -> dict[str, Any]:
        total = self._hits + self._misses
        actual_hit_rate = self._hits / total if total > 0 else 0.0
        return {"hitRate": actual_hit_rate, "hits": self._hits, "misses": self._misses}

    def reset(self) -> None:
        self._hits = 0
        self._misses = 0
