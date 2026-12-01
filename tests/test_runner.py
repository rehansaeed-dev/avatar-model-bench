import json

from avatar_model_bench.domain import GenerationRequest
from avatar_model_bench.registry import ModelRegistry
from avatar_model_bench.runner import ExperimentRunner


def test_mock_run_produces_lineage_manifest(tmp_path):
    request = GenerationRequest(
        "synthetic-001",
        "A calm presenter",
        "https://example.test/avatar.png",
        "https://example.test/speech.wav",
    )
    result = ExperimentRunner(ModelRegistry.from_yaml("models.example.yaml"), tmp_path).run(
        "mock-avatar", request
    )
    assert result.status == "succeeded" and result.artifact_path.is_file()
    manifest = json.loads(result.manifest_path.read_text())
    assert manifest["case"]["input_fingerprints"]["prompt_sha256"]
    assert manifest["model"]["task"] == "image-audio-to-video"


def test_missing_input_is_recorded(tmp_path):
    result = ExperimentRunner(ModelRegistry.from_yaml("models.example.yaml"), tmp_path).run(
        "mock-avatar", GenerationRequest("invalid", "hello")
    )
    assert result.status == "failed" and "missing required inputs" in result.error
