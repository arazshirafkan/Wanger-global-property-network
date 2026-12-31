# WGPN Protocol Overview
## Goals
Versioned, transport-independent contract for discovery, authorisation, source query, evidence response, error reporting, and trust validation.

## Conceptual envelope
Protocol/schema version; message/correlation IDs; issuer/audience/jurisdiction; purpose/legal-basis reference; property reference and namespace; requested scope; issued/expiry times; nonce; source/adapter provenance; result status/completeness; signature metadata. This is conceptual, not a stable wire schema.

## Lifecycle
Discover source; authenticate requester; authorise scope locally; resolve property identifier; query approved adapter; normalise without changing legal meaning; build response with provenance/freshness/limitations; sign; deliver; validate trust, signature, request binding, time, schema, and semantics.

## Result states
- VERIFIED_MATCH: all requested facts were returned by the queried source within the declared scope.
- NO_MATCH_WITHIN_SCOPE: the source returned no matching record for the resolved identifier; this is not a global negative assertion.
- PARTIAL_RESULT: a record matched but one or more requested fields/sources were unavailable.
- INCONCLUSIVE: the source could not establish a reliable match or non-match (for example ambiguous identity).
- STALE_RESULT: the response exceeds the applicable source-specific freshness policy.
- SOURCE_UNAVAILABLE: no usable source response was obtained.
- ACCESS_DENIED / CONSENT_REQUIRED: the request was not legally or operationally authorised.
- IDENTIFIER_AMBIGUOUS / IDENTIFIER_NOT_RESOLVED: the property reference could not be resolved uniquely.
- TRUST_VALIDATION_FAILED: issuer, key, signature, certificate, or trust status could not be validated.
- AUTHORITY_NOT_VERIFIED: registry facts were returned, but the actor's legal authority to transact was not established.

These are mutually distinguishable outcome categories, not a single confidence score. A protocol implementation must not silently convert errors, partial results, stale results, or unresolved identifiers into VERIFIED_MATCH or NO_MATCH_WITHIN_SCOPE. A result may carry additional machine-readable qualifiers, but must preserve the primary state.

No-match only describes query and source scope. It does not prove absence of claims, rights, disputes, or restrictions outside source coverage.

## Error versus result
Transport, authentication, validation, and source failures use stable error codes from ERROR_MODEL.md. A result state describes the evidential outcome; an error code describes why a request could not produce a valid result. Implementations must not encode an error as a successful negative property result.

## Versioning and transport
Use semantic versioning. Breaking changes require a major version and migration plan. Nodes advertise supported versions. HTTP is a practical first transport; TLS does not replace message-level integrity and source trust.