# Avatar Model Bench

**A configuration-driven experiment harness for multimodal avatar-generation APIs.**

Avatar Model Bench turns a messy model-comparison script into a reproducible ML systems workflow. It normalizes image, audio, text, and video inputs across provider APIs; validates model contracts; records input lineage; and stores every run as an auditable experiment artifact.

This is an engineering harness—not a leaderboard and not a prompt collection.

## Why this project exists

Avatar APIs expose different parameter names, required modalities, response shapes, and defaults. That makes fair comparison fragile. This project moves those differences into validated YAML contracts while keeping orchestration, provenance, and artifact handling provider-independent.

```text
model registry + test case
          |
          v
contract validation -> provider adapter -> generation API
          |                                      |
          +---------- run manifest <-------------+
                         |
                 artifact + lineage
```

## Engineering highlights

- Typed domain objects separate model contracts, requests, provider responses, and run results.
- YAML model registry supports heterogeneous modalities and nested response paths.
- Provider protocol isolates API-specific upload and invocation behavior.
- SHA-256 input fingerprints make runs traceable without copying private inputs into metadata.
- Every success or failure produces a versioned manifest.
- Deterministic mock provider makes the complete pipeline testable with no API key or cost.
- CLI, unit tests, packaging, linting, and GitHub Actions are included from the first release.

## Quick start: offline and zero cost

```bash
python -m venv .venv
pip install -e ".[dev]"
cp models.example.yaml models.yaml

avatar-bench --registry models.yaml validate
avatar-bench --registry models.yaml models
avatar-bench --registry models.yaml run \
  --model mock-avatar --case-id demo-001 \
  --image https://example.test/avatar.png \
  --audio https://example.test/speech.wav \
  --prompt "A calm presenter speaking to camera"
```

The run creates `artifacts/<run-id>/manifest.json` and a deterministic mock artifact. Real media, credentials, and private datasets are deliberately absent from this repository.

## Model contract

```yaml
- id: my-avatar-model
  name: My Avatar Model
  provider: fal
  endpoint: provider/endpoint-id
  task: image-audio-to-video
  required_inputs: [image, audio]
  optional_inputs: [prompt]
  input_mapping: {image: image_url, audio: audio_url}
  output_path: [video, url]
  output_type: video
  defaults: {resolution: 720p}
```

## What is demonstrated today

The repository demonstrates contract-driven orchestration, provider isolation, offline execution, failure capture, provenance manifests, and testable artifact handling. It does **not** yet claim a visual-quality leaderboard. Planned evaluation layers include latency/cost summaries, identity similarity, lip-sync confidence, temporal stability, and human-review rubrics.

## Roadmap

1. Experiment-suite matrix for running the same cases across multiple models.
2. Pluggable evaluators for identity, A/V synchronization, and temporal consistency.
3. Cost and retry telemetry with provider/model version capture.
4. Static HTML comparison report with side-by-side artifacts.
5. CI fixtures for multiple response schemas and failure modes.

## Responsible use

Use portraits and voices only with permission. Do not commit credentials, client media, generated outputs with unclear rights, or biometric material. The mock path exists so contributors can verify the architecture safely.

## License

MIT
