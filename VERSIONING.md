# Versioning and Compatibility

This repository versions the published API contract, not the hosted FreeAstro API implementation. Repository releases use semantic version tags. Version segments already present in API paths, such as `/api/v1` and `/api/v2`, are part of the operation name and are governed separately.

## Release classification

- **Patch**: editorial corrections, metadata, validation, or synthetic-example changes that do not alter the accepted request or response contract.
- **Minor**: additive operations, optional request fields, optional response fields, and other backward-compatible contract additions.
- **Major**: removal or renaming of a published operation or field; a new required request field; type, format, range, or enum narrowing; a changed security requirement; or any change that can make a previously valid request invalid.

Before a `1.0.0` release, a potentially breaking contract change increments the minor version and must be called out prominently in the changelog and release notes. After `1.0.0`, it requires a major version.

## Compatibility rules

1. The canonical compatibility boundary is the latest tagged `openapi/freeastro.yaml` plus its referenced public JSON Schemas.
2. The generated JSON representation must be committed with the canonical YAML and must remain deterministic.
3. Additive response fields are normally backward compatible for tolerant JSON consumers, but they can affect clients generated with exhaustive types. Pull requests must flag that risk explicitly.
4. Enum expansion is not treated as automatically safe. Consumers may use exhaustive matching, so every enum addition requires compatibility review and release-note visibility.
5. Deprecation does not remove a contract member. A removal still follows the breaking-change rules and requires migration guidance.
6. A contract release describes reviewed public behavior. The absence of an unreviewed hosted operation from this repository is not a compatibility promise about that operation.

## Security and legal exceptions

FreeAstro API may withdraw exposed secrets, unsafe examples, accidentally published private operations, or unlawfully published material without a normal deprecation period. Any public follow-up should disclose only the minimum safe information and include a migration note when one can be provided safely.
