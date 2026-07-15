# Security Policy

This repository contains only a public contract and validation tooling. It does not contain the hosted service or a runnable implementation.

## Reporting a vulnerability

Do not open a public issue containing an API key, credential, customer payload, private URL, exploit detail, or other sensitive material.

Use the repository's private security-advisory feature when available. If that feature is unavailable, use the official private support channel identified on the FreeAstro API website and include only the minimum information needed to reproduce the issue.

Never send a real API key. Use a placeholder such as `freeastro_test_REPLACE_ME` and redact all customer or account identifiers.

## Scope

Contract issues include accidental exposure of an internal operation, private field, internal URL, credential, customer example, proprietary dataset, or unsafe generated artifact. Hosted-service vulnerabilities should be reported privately through the same process but are remediated outside this repository.
