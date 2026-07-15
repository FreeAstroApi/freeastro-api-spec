#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SPEC_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
YAML_PATH="${SPEC_ROOT}/openapi/freeastro.yaml"
JSON_PATH="${SPEC_ROOT}/openapi/freeastro.json"
TMP_PATH="$(mktemp "${SPEC_ROOT}/openapi/.freeastro.json.XXXXXX")"
trap 'rm -f "${TMP_PATH}"' EXIT

python3 - "${YAML_PATH}" "${TMP_PATH}" <<'PY'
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

mv "${TMP_PATH}" "${JSON_PATH}"
trap - EXIT
echo "Generated ${JSON_PATH} from canonical YAML."
