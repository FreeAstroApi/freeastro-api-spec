# FreeAstro API Specification

[![CI](https://github.com/FreeAstroApi/freeastro-api-spec/actions/workflows/validate.yml/badge.svg)](https://github.com/FreeAstroApi/freeastro-api-spec/actions/workflows/validate.yml)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![OpenAPI 3.1](https://img.shields.io/badge/OpenAPI-3.1-6BA539.svg)](openapi/freeastro.yaml)
[![Release](https://img.shields.io/github/v/release/FreeAstroApi/freeastro-api-spec?display_name=tag&sort=semver)](https://github.com/FreeAstroApi/freeastro-api-spec/releases)

This repository contains the public API specification and JSON Schemas for FreeAstro API. It does not contain the FreeAstro backend, calculation engine, infrastructure, proprietary algorithms, or datasets.

The specification is intended for documentation, request and response validation, and client generation. The hosted API at `https://api.freeastroapi.com` remains the official implementation, and access requires a FreeAstro API key supplied through the `x-api-key` header.

This repository does not provide a self-hosted FreeAstro service. It contains no executable product, server, mock server, SDK, CLI, calculation logic, ephemeris data, deployment stack, or reusable backend infrastructure.

## Current contract scope

This conservative initial contract release covers eight reviewed operations:

- `GET /api/v2/geo/search`;
- `GET /api/v1/moon/phase`;
- `GET /api/v1/moon/month`;
- `GET /api/v1/sky-events`;
- `POST /api/v1/western/signs/sun`;
- `POST /api/v1/western/signs/moon`;
- `POST /api/v1/western/signs/rising`;
- `POST /api/v1/western/signs/midheaven`.

An operation's absence from this repository does not by itself indicate whether that operation exists or is available on the hosted API. New operations are added only after their public fields, examples, security requirements, and compatibility commitments have been reviewed.

## Canonical source

[`openapi/freeastro.yaml`](openapi/freeastro.yaml) is canonical. [`openapi/freeastro.json`](openapi/freeastro.json) is deterministically generated and must not be edited manually.

Public JSON Schemas are grouped by purpose under `schemas/`. Examples under `examples/` are synthetic, minimal, and validated against those schemas. The Moon month example is intentionally abbreviated to one day so the repository does not contain a bulk calculation fixture.

## Validate locally

Requirements:

- Python 3.11 or newer;
- Node.js 20.19 or newer for the pinned Redocly CLI invocation.

```sh
python3 -m pip install -r requirements-validation.txt
./scripts/validate-public-spec.sh
```

Validation parses and lints OpenAPI, checks deterministic YAML-to-JSON generation, validates JSON and examples, verifies the exact export boundary, rejects symlinks and unexpected binaries, and scans for probable secrets, internal URLs, administrative paths, internal security schemes, private source paths, and forbidden content.

To regenerate the derived JSON after editing the YAML:

```sh
./scripts/generate-openapi-json.sh
./scripts/validate-public-spec.sh
```

## Safe export from the private workspace

From the private workspace root, choose a new or empty destination outside the source tree:

```sh
./public-spec/scripts/export-public-spec.sh /absolute/path/freeastro-api-spec-export
```

The export script copies only paths listed in `public-spec-export-manifest.json`. It does not copy Git history, initialize a repository, configure a remote, publish a package, or deploy anything.

## Client generation and support

The contract may be used as input to compatible client generators. A generated client is not officially supported unless FreeAstro API explicitly lists it as supported. Publishing this contract does not guarantee the behavior of every generator or generated client.

## Governance and compatibility

Contract changes are reviewed through pull requests and checked for compatibility, security, export-boundary safety, and deterministic generation. See [`CONTRIBUTING.md`](CONTRIBUTING.md), [`VERSIONING.md`](VERSIONING.md), and the repository's contract-change issue template before proposing a change.

## Licensing and trademarks

The contents of this specification repository are licensed under Apache License 2.0. The license does not grant access to the hosted service, rights to a proprietary implementation or dataset, or rights to the FreeAstro name, logos, or other trademarks. See [`NOTICE`](NOTICE).
