"""Component registry — maps type strings to model classes."""

from __future__ import annotations

from typing import Any, Type

from app.models.base_component import BaseComponent
from app.models import (
    APIGateway,
    CacheNode,
    DatabaseNode,
    LoadBalancer,
    QueueNode,
    ServiceNode,
)

_REGISTRY: dict[str, Type[BaseComponent]] = {
    "api-gateway": APIGateway,
    "service": ServiceNode,
    "database": DatabaseNode,
    "cache": CacheNode,
    "queue": QueueNode,
    "load-balancer": LoadBalancer,
}


def register(component_type: str, cls: Type[BaseComponent]) -> None:
    """Register a new component model at runtime."""
    _REGISTRY[component_type] = cls


def create_component(component_id: str, component_type: str, config: dict[str, Any]) -> BaseComponent:
    """Instantiate a component model by type string."""
    cls = _REGISTRY.get(component_type)
    if cls is None:
        raise ValueError(f"Unknown component type: {component_type}")
    return cls(component_id=component_id, config=config)


def list_types() -> list[str]:
    return list(_REGISTRY.keys())
