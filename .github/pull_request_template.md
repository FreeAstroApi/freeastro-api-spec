## Summary

Describe the public contract or repository-governance change and why it is needed.

## Contract scope

- Operations affected:
- Request or response fields affected:
- Hosted behavior used for verification:

## Compatibility checks

- [ ] I classified the change as patch, additive, or breaking under `VERSIONING.md`.
- [ ] I did not remove or rename a published operation, field, schema, or stable operation ID without a breaking-change plan.
- [ ] I did not add a required request field, narrow a type or range, or narrow an enum without a breaking-change plan.
- [ ] I reviewed enum additions and other changes that may break exhaustive generated clients.
- [ ] I documented deprecations and migration guidance where applicable.

## Security and privacy checks

- [ ] No API keys, credentials, customer data, production payloads, private URLs, or internal operations are included.
- [ ] Examples are synthetic, minimal, and validated against the public schemas.
- [ ] No proprietary implementation, algorithm, dataset, or infrastructure detail is exposed.
- [ ] Security-sensitive details are being handled through a private security advisory, not this pull request.

## Generated and exported artifacts

- [ ] I updated canonical `openapi/freeastro.yaml` before regenerating `openapi/freeastro.json`.
- [ ] Every new file is explicitly allowlisted in both manifest path lists.
- [ ] `./scripts/validate-public-spec.sh` passes locally.

## Approval

- [ ] Product review is complete or not required.
- [ ] Security review is complete or not required.
- [ ] Legal review is complete or not required.
