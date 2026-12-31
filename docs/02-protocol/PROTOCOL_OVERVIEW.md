# WGPN Protocol Overview
## Goals
Versioned, transport-independent contract for discovery, authorisation, source query, evidence response, error reporting, and trust validation.

## Conceptual envelope
Protocol/schema version; message/correlation IDs; issuer/audience/jurisdiction; purpose/legal-basis reference; property reference and namespace; requested scope; issued/expiry times; nonce; source/adapter provenance; evidence outcome; completeness; error code (when no valid evidence outcome exists); signature metadata. This is conceptual, not a stable wire schema.

## Lifecycle
Discover source; authenticate requester; authorise scope locally; resolve property identifier; query approved adapter; normalise without changing legal meaning; build response with provenance/freshness/limitations; sign; deliver; validate trust, signature, request binding, time, schema, and semantics.

## Evidence outcome states
- VERIFIED_MATCH: all requested facts were returned by the queried source within the declared scope.
- NO_MATCH_WITHIN_SCOPE: the source returned no matching record for the resolved identifier; this is not a global negative assertion.
- PARTIAL_RESULT: a record matched but one or more requested fields/sources were unavailable.
- INCONCLUSIVE: the source could not establish a reliable match or non-match.
- STALE_RESULT: the response exceeds the applicable source-specific freshness policy.
- AUTHORITY_NOT_VERIFIED: registry facts were returned, but the actor's legal authority to transact was not established.

These are evidential outcomes, not a single confidence score. A protocol implementation must not silently convert errors, partial results, stale results, or unresolved identifiers into VERIFIED_MATCH or NO_MATCH_WITHIN_SCOPE.

## Request terminal failures
SOURCE_UNAVAILABLE, SOURCE_TIMEOUT, ACCESS_DENIED, CONSENT_REQUIRED, IDENTIFIER_AMBIGUOUS, IDENTIFIER_NOT_RESOLVED, and TRUST_VALIDATION_FAILED are request failures, not property findings. They must be represented using the error channel and stable codes in ERROR_MODEL.md. A failed request must not carry a fabricated negative property result.

No-match only describes query and source scope. It does not prove absence of claims, rights, disputes, or restrictions outside source coverage.

## Error versus result
A response has either a valid evidence outcome or a request error, never both. Transport, authentication, validation, and source failures use stable error codes. A result state describes the evidential outcome; an error code describes why a request could not produce a valid evidence outcome. Implementations must not encode an error as a successful negative property result.

## Versioning and transport
Use semantic versioning. Breaking changes require a major version and migration plan. Nodes advertise supported versions. HTTP is a practical first transport; TLS does not replace message-level integrity and source trust.