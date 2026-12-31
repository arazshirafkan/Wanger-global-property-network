# Error Model
Stable error codes: INVALID_REQUEST, UNSUPPORTED_PROTOCOL_VERSION, UNSUPPORTED_JURISDICTION, IDENTIFIER_AMBIGUOUS, IDENTIFIER_NOT_RESOLVED, AUTHENTICATION_REQUIRED, ACCESS_DENIED, CONSENT_REQUIRED, PURPOSE_NOT_PERMITTED, SOURCE_UNAVAILABLE, SOURCE_TIMEOUT, SOURCE_PARTIAL, SOURCE_DATA_INVALID, SOURCE_RETURNED_UNREQUESTED_FIELD, SOURCE_TIMESTAMP_IN_FUTURE, STALE_RESULT, TRUST_STATUS_UNKNOWN, SIGNATURE_INVALID, REPLAY_DETECTED, RATE_LIMITED, INTERNAL_ERROR.

Each error includes safe message, retryability, correlation ID, and optional remediation. Do not leak sensitive source details or personal data. Partial responses identify missing sources/categories and must never be labelled complete.

## Mapping rules
- A source timeout maps to SOURCE_TIMEOUT; a non-timeout adapter failure maps to SOURCE_UNAVAILABLE.
- Invalid adapter payloads, unexpected fields, and malformed timestamps map to SOURCE_DATA_INVALID or a more specific source-data code.
- A source error must never be converted into NO_MATCH_WITHIN_SCOPE.
- Retryability is source- and operation-specific. A retry must not bypass nonce/replay controls; implementations should define idempotency and safe retry semantics.