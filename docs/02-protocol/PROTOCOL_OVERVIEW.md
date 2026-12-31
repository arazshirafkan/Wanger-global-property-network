# WGPN Protocol Overview
## Goals
Versioned, transport-independent contract for discovery, authorisation, source query, evidence response, error reporting, and trust validation.

## Conceptual envelope
Protocol/schema version; message/correlation IDs; issuer/audience/jurisdiction; purpose/legal-basis reference; property reference and namespace; requested scope; issued/expiry times; nonce; source/adapter provenance; result status/completeness; signature metadata. This is conceptual, not a stable wire schema.

## Lifecycle
Discover source; authenticate requester; authorise scope locally; resolve property identifier; query approved adapter; normalise without changing legal meaning; build response with provenance/freshness/limitations; sign; deliver; validate trust, signature, request binding, time, schema, and semantics.

## Result states
VERIFIED_MATCH, NO_MATCH_WITHIN_SCOPE, PARTIAL_RESULT, INCONCLUSIVE, SOURCE_UNAVAILABLE, ACCESS_DENIED, CONSENT_REQUIRED, STALE_RESULT, IDENTIFIER_AMBIGUOUS, TRUST_VALIDATION_FAILED.

No-match only describes query and source scope. It does not prove absence of claims, rights, disputes, or restrictions outside source coverage.

Use semantic versioning. Breaking changes require a major version and migration plan. Nodes advertise supported versions. HTTP is a practical first transport; TLS does not replace message-level integrity and source trust.
