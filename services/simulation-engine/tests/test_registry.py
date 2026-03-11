"""Smoke test for component registry."""

from app.registry.component_registry import create_component, list_types


def test_list_types():
    types = list_types()
    assert "service" in types
    assert "database" in types
    assert "cache" in types


def test_create_service():
    svc = create_component("test-1", "service", {"replicas": 2, "latency": 30})
    assert svc.component_type == "service"
    assert svc.config["replicas"] == 2
