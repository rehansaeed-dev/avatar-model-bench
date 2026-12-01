from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal


@dataclass(frozen=True)
class ModelSpec:
    id: str
    name: str
    provider: str
    endpoint: str
    task: str
    required_inputs: tuple[str, ...]
    optional_inputs: tuple[str, ...] = ()
    input_mapping: dict[str, str] = field(default_factory=dict)
    output_path: tuple[str | int, ...] = ("video", "url")
    output_type: Literal["image", "video", "audio"] = "video"
    defaults: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if not self.id or not self.id.replace("-", "").replace("_", "").isalnum():
            raise ValueError(f"Invalid model id: {self.id!r}")
        if not self.endpoint:
            raise ValueError(f"Model {self.id!r} requires an endpoint")
        overlap = set(self.required_inputs) & set(self.optional_inputs)
        if overlap:
            raise ValueError(f"Inputs cannot be both required and optional: {sorted(overlap)}")


@dataclass(frozen=True)
class GenerationRequest:
    case_id: str
    prompt: str | None = None
    image: Path | str | list[Path | str] | None = None
    audio: Path | str | None = None
    video: Path | str | None = None
    options: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ProviderResponse:
    media_url: str | None
    raw: dict[str, Any]
    artifact_bytes: bytes | None = None
    artifact_extension: str | None = None


@dataclass(frozen=True)
class RunResult:
    run_id: str
    model_id: str
    case_id: str
    status: Literal["succeeded", "failed"]
    duration_seconds: float
    manifest_path: Path
    artifact_path: Path | None = None
    error: str | None = None
