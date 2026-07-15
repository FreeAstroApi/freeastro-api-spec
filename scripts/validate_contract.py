#!/usr/bin/env python3
"""Validation-only checks for the FreeAstro public contract export."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import warnings
from pathlib import Path
from typing import Any

import yaml

warnings.filterwarnings(
    "ignore",
    message="jsonschema.RefResolver is deprecated.*",
    category=DeprecationWarning,
)
from jsonschema import Draft202012Validator, FormatChecker, RefResolver


PUBLIC_PATHS = {
    "/api/v1/moon/month",
    "/api/v1/moon/phase",
    "/api/v1/sky-events",
    "/api/v1/western/signs/midheaven",
    "/api/v1/western/signs/moon",
    "/api/v1/western/signs/rising",
    "/api/v1/western/signs/sun",
    "/api/v2/geo/search",
}

EXAMPLE_SCHEMAS = {
    "examples/errors/error-response.json": "schemas/errors/error-response.schema.json",
    "examples/requests/geo-search-query.json": "schemas/requests/geo-search-query.schema.json",
    "examples/requests/moon-month-query.json": "schemas/requests/moon-month-query.schema.json",
    "examples/requests/moon-phase-query.json": "schemas/requests/moon-phase-query.schema.json",
    "examples/requests/sky-events-query.json": "schemas/requests/sky-events-query.schema.json",
    "examples/requests/western-sign-request.json": "schemas/requests/western-sign-request.schema.json",
    "examples/responses/city-search-response.json": "schemas/responses/city-search-response.schema.json",
    "examples/responses/moon-month-response.json": "schemas/responses/moon-month-response.schema.json",
    "examples/responses/moon-phase-response.json": "schemas/responses/moon-phase-response.schema.json",
    "examples/responses/sky-events-response.json": "schemas/responses/sky-events-response.schema.json",
    "examples/responses/western-sign-response.json": "schemas/responses/western-sign-response.schema.json",
}

ALLOWED_SCRIPT_PATHS = {
    "scripts/export-public-spec.sh",
    "scripts/generate-openapi-json.sh",
    "scripts/validate-public-spec.sh",
    "scripts/validate_contract.py",
}

TEXT_SUFFIXES = {".json", ".md", ".py", ".sh", ".txt", ".yaml", ".yml"}
IGNORED_PARTS = {".git", "__pycache__"}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def iter_files(root: Path) -> list[Path]:
    return sorted(
        path
        for path in root.rglob("*")
        if path.is_file() and not any(part in IGNORED_PARTS for part in path.parts)
    )


def relative_files(root: Path) -> set[str]:
    return {path.relative_to(root).as_posix() for path in iter_files(root)}


def check_manifest(root: Path) -> tuple[Path, dict[str, Any], str]:
    exported_manifest = root / "public-spec-export-manifest.json"
    private_manifest = root.parent / "public-spec-export-manifest.json"

    if exported_manifest.is_file():
        manifest_path = exported_manifest
        layout = "exported"
        expected_key = "exportedPaths"
        inventory_root = root
    elif root.name == "public-spec" and private_manifest.is_file():
        manifest_path = private_manifest
        layout = "private"
        expected_key = "allowedPaths"
        inventory_root = root.parent
    else:
        raise ValueError("Could not locate public-spec-export-manifest.json")

    manifest = load_json(manifest_path)
    allowed = manifest.get(expected_key)
    if not isinstance(allowed, list) or not allowed or not all(isinstance(item, str) for item in allowed):
        raise ValueError(f"Manifest {expected_key} must be a non-empty string array")
    if len(allowed) != len(set(allowed)):
        raise ValueError(f"Manifest {expected_key} contains duplicate paths")

    for item in allowed:
        posix = Path(item)
        if posix.is_absolute() or ".." in posix.parts or item.endswith("/"):
            raise ValueError(f"Unsafe or non-file manifest entry: {item}")

    if layout == "private":
        actual = {"public-spec-export-manifest.json"}
        actual.update(f"public-spec/{item}" for item in relative_files(root))
    else:
        actual = relative_files(inventory_root)

    expected = set(allowed)
    missing = sorted(expected - actual)
    unexpected = sorted(actual - expected)
    if missing or unexpected:
        raise ValueError(f"Export boundary mismatch; missing={missing}, unexpected={unexpected}")

    source_paths = manifest.get("allowedPaths", [])
    exported_paths = manifest.get("exportedPaths", [])
    if len(source_paths) != len(exported_paths):
        raise ValueError("Source and exported allowlists must have the same number of files")

    expected_destinations = {
        source if source == "public-spec-export-manifest.json" else source.removeprefix("public-spec/")
        for source in source_paths
    }
    if expected_destinations != set(exported_paths):
        raise ValueError("exportedPaths does not exactly map the allowed source paths")

    return manifest_path, manifest, layout


def check_files(root: Path, manifest: dict[str, Any]) -> None:
    forbidden = manifest.get("forbiddenPatterns", [])
    for path in [root, *root.rglob("*")]:
        if any(part in IGNORED_PARTS for part in path.parts):
            continue
        if path.is_symlink():
            raise ValueError(f"Symbolic links are forbidden: {path}")

    for path in iter_files(root):
        relative = path.relative_to(root).as_posix()
        if path.stat().st_size > 500_000:
            raise ValueError(f"File exceeds the public-contract size limit: {relative}")
        if path.name not in {"CODEOWNERS", "LICENSE", "NOTICE"} and path.suffix.lower() not in TEXT_SUFFIXES:
            raise ValueError(f"Unexpected file type: {relative}")
        data = path.read_bytes()
        if b"\x00" in data:
            raise ValueError(f"Unexpected binary content: {relative}")

        for pattern in forbidden:
            normalized = relative.lower()
            candidate = pattern.lower()
            if candidate.endswith("/") and candidate in f"{normalized}/":
                raise ValueError(f"Forbidden path pattern {pattern}: {relative}")
            if fnmatch.fnmatch(normalized, candidate):
                raise ValueError(f"Forbidden path pattern {pattern}: {relative}")

        if path.suffix.lower() in {".py", ".sh"} and relative not in ALLOWED_SCRIPT_PATHS:
            raise ValueError(f"Executable code is not validation-only allowlisted: {relative}")


def check_text_content(root: Path) -> None:
    internal_url = re.compile(
        r"https?://(?:localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|"
        r"172\.(?:1[6-9]|2\d|3[01])\.\d+\.\d+|[^\s/]*(?:staging|internal|dev)[^\s/]*)",
        re.IGNORECASE,
    )
    probable_secret = re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
        r"\b(?:sk_(?:live|test)|rk_(?:live|test)|whsec_)[A-Za-z0-9_-]{12,}|"
        r"\bgh[pousr]_[A-Za-z0-9]{20,}|"
        r"\beyJ[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{10,}"
    )
    home_prefix = "/" + "Users/"
    private_directories = "(?:back" + "end|front" + "end|routers|core)/"
    private_source_path = re.compile(home_prefix + r"|(?:^|[\s`\"'])" + private_directories)
    forbidden_endpoint = re.compile(r"/api/v\d+/(?:admin|analytics|auth|billing|settings|webhooks)(?:/|\b)")
    email_address = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)

    for path in iter_files(root):
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        if internal_url.search(text):
            raise ValueError(f"Internal, staging, development, or private-network URL in {relative}")
        if probable_secret.search(text):
            raise ValueError(f"Probable secret in {relative}")
        if relative != "public-spec-export-manifest.json" and private_source_path.search(text):
            raise ValueError(f"Private source path in {relative}")
        if forbidden_endpoint.search(text):
            raise ValueError(f"Administrative or internal endpoint in {relative}")
        if email_address.search(text):
            raise ValueError(f"Email address is not allowed in the public export: {relative}")


def walk_keys(value: Any, *, path: str = "$") -> None:
    if isinstance(value, dict):
        for key, child in value.items():
            if isinstance(key, str) and key.lower().startswith("x-"):
                raise ValueError(f"Vendor extension is not allowlisted: {path}.{key}")
            walk_keys(child, path=f"{path}.{key}")
    elif isinstance(value, list):
        if len(value) > 100:
            raise ValueError(f"Large collection is forbidden at {path}")
        for index, child in enumerate(value):
            walk_keys(child, path=f"{path}[{index}]")


def check_json_and_schemas(root: Path) -> None:
    for path in iter_files(root):
        if path.suffix.lower() == ".json":
            document = load_json(path)
            walk_keys(document)

    for schema_path in sorted((root / "schemas").rglob("*.schema.json")):
        schema = load_json(schema_path)
        Draft202012Validator.check_schema(schema)

    for example_relative, schema_relative in EXAMPLE_SCHEMAS.items():
        example_path = root / example_relative
        schema_path = root / schema_relative
        instance = load_json(example_path)
        schema = load_json(schema_path)
        resolver = RefResolver(base_uri=schema_path.resolve().as_uri(), referrer=schema)
        validator = Draft202012Validator(
            schema,
            resolver=resolver,
            format_checker=FormatChecker(),
        )
        errors = sorted(validator.iter_errors(instance), key=lambda error: list(error.path))
        if errors:
            messages = "; ".join(error.message for error in errors)
            raise ValueError(f"Example {example_relative} failed {schema_relative}: {messages}")


def check_openapi(root: Path) -> None:
    yaml_path = root / "openapi/freeastro.yaml"
    json_path = root / "openapi/freeastro.json"
    document = yaml.safe_load(yaml_path.read_text(encoding="utf-8"))
    generated = json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    if json_path.read_text(encoding="utf-8") != generated:
        raise ValueError("Generated OpenAPI JSON does not match canonical YAML")

    if document.get("openapi") != "3.1.0":
        raise ValueError("The public contract must preserve OpenAPI 3.1.0")
    if set(document.get("paths", {})) != PUBLIC_PATHS:
        raise ValueError("OpenAPI paths differ from the reviewed public allowlist")
    if document.get("servers") != [
        {"url": "https://api.freeastroapi.com", "description": "Hosted FreeAstro API"}
    ]:
        raise ValueError("OpenAPI servers must contain only the reviewed production origin")

    schemes = document.get("components", {}).get("securitySchemes", {})
    if set(schemes) != {"ApiKeyAuth"}:
        raise ValueError("Only the public API-key security scheme is allowed")
    scheme = schemes["ApiKeyAuth"]
    if scheme.get("type") != "apiKey" or scheme.get("in") != "header" or scheme.get("name") != "x-api-key":
        raise ValueError("The public security scheme must use the x-api-key header")

    operation_ids: set[str] = set()
    methods = {"get", "post", "put", "patch", "delete", "head", "options"}
    for api_path, path_item in document["paths"].items():
        for method, operation in path_item.items():
            if method.lower() not in methods:
                continue
            if not operation.get("summary"):
                raise ValueError(f"Missing operation summary: {method.upper()} {api_path}")
            if not operation.get("tags"):
                raise ValueError(f"Missing operation tag: {method.upper()} {api_path}")
            operation_id = operation.get("operationId")
            if not operation_id:
                raise ValueError(f"Missing operationId: {method.upper()} {api_path}")
            if operation_id in operation_ids:
                raise ValueError(f"Duplicate operationId: {operation_id}")
            operation_ids.add(operation_id)
            if not any(str(status).startswith("4") for status in operation.get("responses", {})):
                raise ValueError(f"Missing 4xx response: {method.upper()} {api_path}")
    walk_keys(document)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True, type=Path)
    args = parser.parse_args()

    root = args.root.resolve()
    if not root.is_dir():
        raise SystemExit(f"Specification root does not exist: {root}")

    _, manifest, layout = check_manifest(root)
    check_files(root, manifest)
    check_text_content(root)
    check_json_and_schemas(root)
    check_openapi(root)
    print(f"Contract, examples, security scans, and {layout} export boundary are valid.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
