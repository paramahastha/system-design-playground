"""Metrics collector — aggregates per-tick metrics across components."""

from __future__ import annotations

from typing import Any


class MetricsCollector:
    def __init__(self):
        self._latencies: list[float] = []
        self._throughput: int = 0
        self._per_component: dict[str, dict[str, Any]] = {}

    def record_latency(self, latency_ms: float) -> None:
        self._latencies.append(latency_ms)

    def record_throughput(self, count: int = 1) -> None:
        self._throughput += count

    def record_component_metrics(self, component_id: str, metrics: dict[str, Any]) -> None:
        self._per_component[component_id] = metrics

    def percentile(self, p: float) -> float:
        if not self._latencies:
            return 0.0
        sorted_lat = sorted(self._latencies)
        idx = int(len(sorted_lat) * p / 100)
        return sorted_lat[min(idx, len(sorted_lat) - 1)]

    def snapshot(self) -> dict[str, Any]:
        return {
            "throughput": self._throughput,
            "avg_latency": sum(self._latencies) / len(self._latencies) if self._latencies else 0.0,
            "p50_latency": self.percentile(50),
            "p95_latency": self.percentile(95),
            "p99_latency": self.percentile(99),
            "per_component": dict(self._per_component),
        }

    def reset(self) -> None:
        self._latencies.clear()
        self._throughput = 0
        self._per_component.clear()
