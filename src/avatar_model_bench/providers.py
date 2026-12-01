import json
import os
from typing import Protocol

from .domain import ModelSpec, ProviderResponse


class Provider(Protocol):
    def upload(self, value: str) -> str: ...
    def generate(self, model: ModelSpec, arguments: dict) -> ProviderResponse: ...


class MockProvider:
    """Deterministic zero-cost provider for CI and architecture demos."""

    def upload(self, value):
        return f"mock://upload/{value.replace(chr(92), '/').rsplit('/', 1)[-1]}"

    def generate(self, model, arguments):
        payload = {
            "provider": "mock",
            "model": model.id,
            "task": model.task,
            "received_argument_names": sorted(arguments),
        }
        return ProviderResponse(
            None, payload, (json.dumps(payload, indent=2) + "\n").encode(), "json"
        )


class FalProvider:
    def __init__(self):
        if not os.getenv("FAL_KEY", "").strip():
            raise RuntimeError("FAL_KEY is required for provider='fal'; mock runs need no key")

    @staticmethod
    def _client():
        try:
            import fal_client
        except ImportError as exc:
            raise RuntimeError("Install with: pip install -e '.[fal]'") from exc
        return fal_client

    def upload(self, value):
        return self._client().upload_file(value)

    def generate(self, model, arguments):
        raw = self._client().subscribe(model.endpoint, arguments=arguments, with_logs=True)
        return ProviderResponse(_nested(raw, model.output_path), raw)


def _nested(value, path):
    current = value
    for key in path:
        if (
            isinstance(key, int)
            and isinstance(current, list)
            and 0 <= key < len(current)
            or isinstance(key, str)
            and isinstance(current, dict)
            and key in current
        ):
            current = current[key]
        else:
            return None
    return current
