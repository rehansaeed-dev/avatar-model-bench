import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .domain import GenerationRequest
from .registry import ModelRegistry
from .runner import ExperimentRunner


def main():
    parser = argparse.ArgumentParser(prog="avatar-bench")
    parser.add_argument("--registry", type=Path, default=Path("models.yaml"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    sub.add_parser("models")
    run = sub.add_parser("run")
    run.add_argument("--model", required=True)
    run.add_argument("--case-id", required=True)
    run.add_argument("--prompt")
    run.add_argument("--image", action="append")
    run.add_argument("--audio")
    run.add_argument("--video")
    run.add_argument("--option", action="append", default=[])
    run.add_argument("--artifacts", type=Path, default=Path("artifacts"))
    args = parser.parse_args()
    registry = ModelRegistry.from_yaml(args.registry)
    if args.command == "validate":
        print(f"Valid registry: {len(registry.list())} model(s)")
        return 0
    if args.command == "models":
        for model in registry.list():
            print(f"{model.id:24} {model.provider:8} {model.task:22} {model.name}")
        return 0
    request = GenerationRequest(
        args.case_id,
        args.prompt,
        args.image
        if args.image and len(args.image) > 1
        else (args.image[0] if args.image else None),
        args.audio,
        args.video,
        _options(args.option),
    )
    result = ExperimentRunner(registry, args.artifacts).run(args.model, request)
    print(json.dumps(asdict(result), indent=2, default=str))
    return 0 if result.status == "succeeded" else 1


def _options(items):
    result = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"Option must be KEY=VALUE: {item}")
        key, value = item.split("=", 1)
        result[key.strip()] = value.strip()
    return result


if __name__ == "__main__":
    raise SystemExit(main())
