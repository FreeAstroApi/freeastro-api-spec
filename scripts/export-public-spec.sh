#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "Usage: $0 /absolute/path/to/new-export-directory" >&2
  exit 2
fi

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SPEC_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
PRIVATE_ROOT="$(cd "${SPEC_ROOT}/.." && pwd)"
MANIFEST="${PRIVATE_ROOT}/public-spec-export-manifest.json"
DESTINATION="$1"

[[ -f "${MANIFEST}" ]] || {
  echo "The private-workspace export manifest was not found." >&2
  exit 1
}

python3 - "${PRIVATE_ROOT}" "${DESTINATION}" <<'PY'
import sys
from pathlib import Path

source = Path(sys.argv[1]).resolve()
destination = Path(sys.argv[2]).expanduser().resolve()
if source == destination or source in destination.parents:
    raise SystemExit("Export destination must be outside the private workspace.")
if destination.exists():
    raise SystemExit("Export destination already exists; choose a new path.")
PY

"${SPEC_ROOT}/scripts/validate-public-spec.sh"
mkdir -p "${DESTINATION}"

python3 - "${MANIFEST}" <<'PY' | while IFS=$'\t' read -r source_path destination_path; do
import json
import sys
from pathlib import PurePosixPath

manifest = json.load(open(sys.argv[1], encoding="utf-8"))
for source in manifest["allowedPaths"]:
    source_path = PurePosixPath(source)
    if source == "public-spec-export-manifest.json":
        destination = source
    else:
        parts = source_path.parts
        if not parts or parts[0] != "public-spec":
            raise SystemExit(f"Unexpected allowlisted source prefix: {source}")
        destination = str(PurePosixPath(*parts[1:]))
    print(f"{source}\t{destination}")
PY
  SOURCE_FILE="${PRIVATE_ROOT}/${source_path}"
  DESTINATION_FILE="${DESTINATION}/${destination_path}"

  [[ -f "${SOURCE_FILE}" ]] || {
    echo "Allowlisted source is missing: ${source_path}" >&2
    exit 1
  }
  [[ ! -L "${SOURCE_FILE}" ]] || {
    echo "Symbolic links are forbidden: ${source_path}" >&2
    exit 1
  }

  python3 - "${PRIVATE_ROOT}" "${SOURCE_FILE}" <<'PY'
import sys
from pathlib import Path

root = Path(sys.argv[1]).resolve()
source = Path(sys.argv[2]).resolve(strict=True)
if root != source and root not in source.parents:
    raise SystemExit(f"Allowlisted source escapes the private workspace: {source}")
if b"\x00" in source.read_bytes():
    raise SystemExit(f"Unexpected binary file: {source}")
PY

  mkdir -p "$(dirname "${DESTINATION_FILE}")"
  cp -p "${SOURCE_FILE}" "${DESTINATION_FILE}"
done

"${DESTINATION}/scripts/validate-public-spec.sh"

echo "Export inventory:"
find "${DESTINATION}" -type f -print | sed "s#^${DESTINATION}/##" | LC_ALL=C sort
