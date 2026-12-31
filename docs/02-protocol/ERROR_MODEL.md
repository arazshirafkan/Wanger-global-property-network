# Error Model

Stable machine-readable error codes used by the Phase 0 demonstrator and intended protocol vocabulary:

| Code | Meaning |
|---|---|
| INVALID_REQUEST | Request envelope is malformed or fails structural validation. |
| INVALID_REQUEST_ENVELOPE | A required request envelope value is missing, blank, or exceeds its documented bound. |
| INVALID_REQUESTED_FIELDS | Requested fields are missing, empty, or not represented as the required list/tuple type. |
| DUPLICATE_REQUESTED_FIELDS | The request repeats a field. |
| UNSUPPORTED_REQUESTED_FIELD | The request asks for a field not supported by this protocol version. |
| INVALID_TIMESTAMP | A timestamp is malformed. |
| TIMESTAMP_MUST_INCLUDE_TIMEZONE | A timestamp has no UTC offset. |
| REQUEST_ISSUED_IN_FUTURE | The request issue time is beyond the permitted clock-skew allowance. |
| REQUEST_EXPIRED | The request expiry has passed or is not later than its issue time. |
| REQUEST_LIFETIME_TOO_LONG | The requested validity interval exceeds the protocol maximum. |
| REQUEST_TOO_OLD | The request issue time exceeds the maximum accepted age. |
| UNSUPPORTED_PROTOCOL_VERSION | The protocol version is not supported. |
| UNSUPPORTED_JURISDICTION | No participating jurisdiction profile is available. |
| JURISDICTION_MISMATCH | The request jurisdiction does not match the receiving national node. |
| IDENTIFIER_AMBIGUOUS | The supplied identifier maps to more than one candidate. |
| IDENTIFIER_NOT_RESOLVED | The network identifier cannot be mapped to a national identifier. |
| AUTHENTICATION_REQUIRED | The requester has not authenticated. |
| ACCESS_DENIED | The requester is not authorised for this operation. |
| CONSENT_REQUIRED | A legally required consent has not been supplied. |
| PURPOSE_NOT_PERMITTED | The declared purpose is not permitted by the source policy. |
| SOURCE_UNAVAILABLE | The source or adapter failed without a timeout. |
| SOURCE_TIMEOUT | The source did not respond within the allowed time. |
| SOURCE_PARTIAL | The source returned an incomplete result. |
| SOURCE_DATA_INVALID | The source payload, field type, or source timestamp is malformed or violates its schema. |
| SOURCE_RETURNED_UNREQUESTED_FIELD | The source returned a field not requested by the caller. |
| SOURCE_TIMESTAMP_IN_FUTURE | A source-effective timestamp exceeds the permitted clock-skew allowance. |
| STALE_RESULT | The source result fails the applicable freshness policy. |
| TRUST_STATUS_UNKNOWN | The participant or trust anchor cannot be evaluated. |
| TRUST_VALIDATION_FAILED | The supplied participant, key, or trust evidence failed validation. |
| SIGNATURE_INVALID | The response signature or integrity proof is invalid. |
| REPLAY_DETECTED | A previously consumed nonce/request is presented again. |
| RATE_LIMITED | The requester has exceeded an applicable rate limit. |
| INTERNAL_ERROR | An unexpected internal failure occurred. |

Each error includes a safe message, retryability, and correlation ID in a production API, plus optional remediation. Do not leak sensitive source details or personal data. Partial responses identify missing sources/categories and must never be labelled complete.

## Mapping rules

- A source timeout maps to SOURCE_TIMEOUT; a non-timeout adapter failure maps to SOURCE_UNAVAILABLE.
- Invalid adapter payloads, unexpected field types, and malformed source timestamps map to SOURCE_DATA_INVALID. An unrequested field maps to SOURCE_RETURNED_UNREQUESTED_FIELD.
- Request timestamp parsing errors map to INVALID_TIMESTAMP or TIMESTAMP_MUST_INCLUDE_TIMEZONE; source timestamp parsing errors map to SOURCE_DATA_INVALID.
- A source error must never be converted into NO_MATCH_WITHIN_SCOPE.
- Retryability is source- and operation-specific. A retry must not bypass nonce/replay controls; implementations should define idempotency and safe retry semantics.
- Error codes are not a substitute for jurisdiction-specific legal explanations or user-facing remediation.
