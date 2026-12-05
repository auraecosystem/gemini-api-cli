"""Validate Aura YAML manifests against their JSON Schemas."""

import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from jsonschema.exceptions import SchemaError, ValidationError

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "manifest.schema.json"
MANIFEST_PATH = ROOT / "src" / "config" / "aura.manifest.yaml"


def main() -> int:
    try:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
        validator = Draft202012Validator(schema, format_checker=FormatChecker())
        errors = sorted(validator.iter_errors(manifest), key=lambda error: list(error.path))
        if errors:
            for error in errors:
                location = ".".join(str(part) for part in error.path) or "<root>"
                print(f"[FAIL] {location}: {error.message}", file=sys.stderr)
            return 1
    except (OSError, json.JSONDecodeError, yaml.YAMLError, SchemaError, ValidationError) as exc:
        print(f"[FAIL] Manifest validation: {exc}", file=sys.stderr)
        return 1

    print(f"[OK] {MANIFEST_PATH.name} validated against {SCHEMA_PATH.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
