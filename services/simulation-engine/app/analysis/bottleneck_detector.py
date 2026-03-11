"""Bottleneck detection — runs after each simulation tick."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Alert:
    component_id: str
    severity: str      # "warning" | "critical"
    signal: str        # e.g. "high_utilization", "saturation"
    value: float


UTILIZATION_WARNING = 0.80
UTILIZATION_CRITICAL = 0.95
QUEUE_GROWTH_TICKS = 5
LATENCY_SPIKE_FACTOR = 2.0


class BottleneckDetector:
    def __init__(self):
        self._queue_history: dict[str, list[int]] = {}
        self._baseline_latencies: dict[str, float] = {}

    def analyze(self, per_component: dict[str, dict[str, Any]]) -> list[Alert]:
        alerts: list[Alert] = []

        for cid, metrics in per_component.items():
            utilization = metrics.get("utilization", 0.0)

            if utilization > UTILIZATION_CRITICAL:
                alerts.append(Alert(component_id=cid, severity="critical", signal="saturation", value=utilization))
            elif utilization > UTILIZATION_WARNING:
                alerts.append(Alert(component_id=cid, severity="warning", signal="high_utilization", value=utilization))

            # Queue depth growth detection
            depth = metrics.get("depth")
            if depth is not None:
                history = self._queue_history.setdefault(cid, [])
                history.append(depth)
                if len(history) > QUEUE_GROWTH_TICKS:
                    history.pop(0)
                if len(history) == QUEUE_GROWTH_TICKS and all(history[i] < history[i + 1] for i in range(len(history) - 1)):
                    alerts.append(Alert(component_id=cid, severity="warning", signal="queue_buildup", value=float(depth)))

        return alerts

    def reset(self) -> None:
        self._queue_history.clear()
        self._baseline_latencies.clear()
