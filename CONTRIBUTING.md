# Contributing

This repository accepts changes to the public API contract and its validation-only maintenance files. It does not accept backend, frontend, SDK, CLI, mock-server, calculation, infrastructure, deployment, database, billing, entitlement, or proprietary dataset code.

## Contract changes

1. Edit `openapi/freeastro.yaml`, the relevant public JSON Schemas, and synthetic examples.
2. Do not copy private application models or production payloads. Define the smallest stable public shape independently.
3. Keep examples fictional and small. Never use logs, customer data, real API keys, support payloads, or bulk engine snapshots.
4. Preserve stable operation IDs. Treat removal, renaming, type narrowing, required-field additions, and enum narrowing as potentially breaking changes.
5. Run:

```sh
python3 -m pip install -r requirements-validation.txt
./scripts/generate-openapi-json.sh
./scripts/validate-public-spec.sh
```

6. Commit the canonical YAML and regenerated JSON together.

## Export-boundary changes

Every new repository file must be reviewed and added explicitly to both `allowedPaths` and `exportedPaths` in `public-spec-export-manifest.json`. A directory name or absence from a forbidden-pattern list is never sufficient approval.

## Pull requests

A contract pull request should state:

- the public operation and fields affected;
- whether the change is backward compatible;
- how deployed behavior was verified without customer data;
- which examples and schemas changed;
- whether legal, security, or product approval is required.
