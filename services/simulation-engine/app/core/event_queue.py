"""Priority queue for discrete simulation events."""

from __future__ import annotations

import heapq
from dataclasses import dataclass, field
from typing import Any


@dataclass(order=True)
class SimEvent:
    tick: int
    payload: Any = field(compare=False)


class EventQueue:
    def __init__(self):
        self._heap: list[SimEvent] = []

    def push(self, event: SimEvent) -> None:
        heapq.heappush(self._heap, event)

    def pop(self) -> SimEvent:
        return heapq.heappop(self._heap)

    def peek(self) -> SimEvent | None:
        return self._heap[0] if self._heap else None

    def is_empty(self) -> bool:
        return len(self._heap) == 0

    def __len__(self) -> int:
        return len(self._heap)
