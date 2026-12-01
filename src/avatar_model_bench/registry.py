from pathlib import Path

import yaml

from .domain import ModelSpec

DEFAULT_MAPPING = {
    "image": "image_url",
    "audio": "audio_url",
    "video": "video_url",
    "prompt": "prompt",
}


class ModelRegistry:
    def __init__(self, models):
        ids = [m.id for m in models]
        duplicates = sorted({x for x in ids if ids.count(x) > 1})
        if duplicates:
            raise ValueError(f"Duplicate model ids: {duplicates}")
        self._models = {m.id: m for m in models}

    @classmethod
    def from_yaml(cls, path):
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        rows = data.get("models") if isinstance(data, dict) else data
        if not isinstance(rows, list):
            raise TypeError("Registry must contain a models list")
        return cls([_parse(row) for row in rows])

    def get(self, model_id):
        if model_id not in self._models:
            raise KeyError(f"Unknown model {model_id!r}; available: {sorted(self._models)}")
        return self._models[model_id]

    def list(self):
        return list(self._models.values())


def _parse(row):
    return ModelSpec(
        id=str(row.get("id", "")),
        name=str(row.get("name") or row.get("id") or ""),
        provider=str(row.get("provider", "mock")),
        endpoint=str(row.get("endpoint", "")),
        task=str(row.get("task", "custom")),
        required_inputs=tuple(row.get("required_inputs") or ()),
        optional_inputs=tuple(row.get("optional_inputs") or ()),
        input_mapping={**DEFAULT_MAPPING, **(row.get("input_mapping") or {})},
        output_path=tuple(row.get("output_path") or ("video", "url")),
        output_type=row.get("output_type", "video"),
        defaults=dict(row.get("defaults") or {}),
    )
