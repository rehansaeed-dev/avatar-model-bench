import hashlib
import json
import time
import urllib.request
import uuid
from datetime import UTC, datetime
from pathlib import Path

from .domain import RunResult
from .providers import FalProvider, MockProvider


class ExperimentRunner:
    def __init__(self, registry, artifact_root="artifacts"):
        self.registry, self.artifact_root = registry, Path(artifact_root)

    def run(self, model_id, request):
        model = self.registry.get(model_id)
        run_id = f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{uuid.uuid4().hex[:8]}"
        run_dir = self.artifact_root / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        started = time.perf_counter()
        manifest = {
            "schema_version": "1.0",
            "run_id": run_id,
            "created_at": datetime.now(UTC).isoformat(),
            "model": {
                "id": model.id,
                "provider": model.provider,
                "endpoint": model.endpoint,
                "task": model.task,
            },
            "case": {"id": request.case_id, "input_fingerprints": _fingerprints(request)},
            "options": {**model.defaults, **request.options},
        }
        artifact_path = None
        try:
            provider = MockProvider() if model.provider == "mock" else FalProvider()
            response = provider.generate(model, build_arguments(model, request, provider))
            if response.artifact_bytes is not None:
                artifact_path = run_dir / f"output.{response.artifact_extension or 'bin'}"
                artifact_path.write_bytes(response.artifact_bytes)
            elif response.media_url:
                artifact_path = run_dir / f"output.{_extension(model.output_type)}"
                urllib.request.urlretrieve(response.media_url, artifact_path)
            else:
                raise RuntimeError("Provider returned no artifact")
            manifest["status"], error = "succeeded", None
            manifest["provider_response_keys"] = sorted(response.raw)
        except Exception as exc:  # noqa: BLE001 - failures are persisted as experiment results
            error = f"{type(exc).__name__}: {exc}"
            manifest.update(status="failed", error=error)
        duration = time.perf_counter() - started
        manifest.update(
            duration_seconds=round(duration, 6),
            artifact=artifact_path.name if artifact_path else None,
        )
        manifest_path = run_dir / "manifest.json"
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        return RunResult(
            run_id,
            model.id,
            request.case_id,
            manifest["status"],
            duration,
            manifest_path,
            artifact_path,
            error,
        )


def build_arguments(model, request, provider):
    values = {
        "image": request.image,
        "audio": request.audio,
        "video": request.video,
        "prompt": request.prompt,
    }
    missing = [kind for kind in model.required_inputs if not values.get(kind)]
    if missing:
        raise ValueError(f"Model {model.id} is missing required inputs: {missing}")
    arguments = {**model.defaults, **request.options}
    for kind in (*model.required_inputs, *model.optional_inputs):
        value = values.get(kind)
        if value is None:
            continue
        key = model.input_mapping[kind]
        if kind == "image" and isinstance(value, list):
            uploaded = [_materialize(item, provider) for item in value]
            arguments[key] = uploaded if key.endswith("s") else uploaded[0]
        elif kind == "prompt":
            arguments[key] = str(value).strip()
        else:
            arguments[key] = _materialize(value, provider)
    return arguments


def _materialize(value, provider):
    text = str(value)
    if text.startswith(("http://", "https://", "mock://")):
        return text
    path = Path(text)
    if not path.is_file():
        raise FileNotFoundError(path)
    return provider.upload(str(path))


def _fingerprints(request):
    result = {}
    for kind in ("image", "audio", "video"):
        value = getattr(request, kind)
        items = value if isinstance(value, list) else ([value] if value else [])
        result[kind] = [_fingerprint(item) for item in items]
    if request.prompt:
        result["prompt_sha256"] = hashlib.sha256(request.prompt.encode()).hexdigest()
    return result


def _fingerprint(value):
    path = Path(str(value))
    if path.is_file():
        return {
            "name": path.name,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "bytes": path.stat().st_size,
        }
    return {"remote": True, "sha256": hashlib.sha256(str(value).encode()).hexdigest()}


def _extension(kind):
    return {"video": "mp4", "image": "png", "audio": "wav"}[kind]
