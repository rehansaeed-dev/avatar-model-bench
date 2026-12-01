import pytest

from avatar_model_bench.registry import ModelRegistry


def test_example_registry_is_valid():
    registry = ModelRegistry.from_yaml("models.example.yaml")
    assert [m.id for m in registry.list()] == ["mock-avatar", "example-fal-avatar"]


def test_unknown_model_has_actionable_error():
    registry = ModelRegistry.from_yaml("models.example.yaml")
    with pytest.raises(KeyError, match="available"):
        registry.get("missing")
