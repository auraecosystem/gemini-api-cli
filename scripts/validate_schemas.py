import json
import sys
from pathlib import Path
import yaml
from jsonschema import validate, ValidationError

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "manifest.schema.json"
MANIFEST_PATH = ROOT / "src" / "config" / "aura.manifest.yaml"

def main() -> int:
    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    manifest = yaml.safe_load(MANIFEST_PATH.read_text(encoding="utf-8"))
    try:
        validate(instance=manifest, schema=schema)
        print(f"[OK] {MANIFEST_PATH.name} validated against {SCHEMA_PATH.name}")
        return 0
    except ValidationError as exc:
        print(f"[FAIL] Schema validation error: {exc.message}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
