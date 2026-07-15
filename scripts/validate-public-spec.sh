#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SPEC_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
YAML_PATH="${SPEC_ROOT}/openapi/freeastro.yaml"
JSON_PATH="${SPEC_ROOT}/openapi/freeastro.json"
TMP_JSON="$(mktemp)"
trap 'rm -f "${TMP_JSON}"' EXIT

python3 -c 'import jsonschema, openapi_spec_validator, yaml' >/dev/null

python3 - "${YAML_PATH}" "${TMP_JSON}" <<'PY'
import json
import sys
from pathlib import Path

import yaml

source = Path(sys.argv[1])
destination = Path(sys.argv[2])
document = yaml.safe_load(source.read_text(encoding="utf-8"))
destination.write_text(
    json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
PY

cmp -s "${TMP_JSON}" "${JSON_PATH}" || {
  echo "OpenAPI JSON drift detected. Run ./scripts/generate-openapi-json.sh." >&2
  exit 1
}

python3 - "${YAML_PATH}" <<'PY'
import sys
from pathlib import Path

import yaml
from openapi_spec_validator import validate

path = Path(sys.argv[1]).resolve()
document = yaml.safe_load(path.read_text(encoding="utf-8"))
validate(document, base_uri=path.as_uri())
PY

if command -v npx >/dev/null 2>&1 && python3 - <<'PY' >/dev/null 2>&1
import subprocess
import sys

result = subprocess.run(["npx", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
raise SystemExit(0 if result.returncode == 0 else 1)
PY
then
  npx --yes @redocly/cli@2.39.0 lint "${YAML_PATH}" --config "${SPEC_ROOT}/.redocly.yaml"
else
  echo "Redocly CLI skipped because the local Node.js runtime is unavailable; Python OpenAPI validation and governance lint checks still ran." >&2
fi
python3 "${SCRIPT_DIR}/validate_contract.py" --root "${SPEC_ROOT}"

echo "Public specification validation passed."
