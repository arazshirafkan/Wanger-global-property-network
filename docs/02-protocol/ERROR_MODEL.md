# Error Model
Stable error codes: INVALID_REQUEST, UNSUPPORTED_PROTOCOL_VERSION, UNSUPPORTED_JURISDICTION, IDENTIFIER_AMBIGUOUS, IDENTIFIER_NOT_RESOLVED, AUTHENTICATION_REQUIRED, ACCESS_DENIED, CONSENT_REQUIRED, PURPOSE_NOT_PERMITTED, SOURCE_UNAVAILABLE, SOURCE_TIMEOUT, SOURCE_PARTIAL, SOURCE_DATA_INVALID, STALE_RESULT, TRUST_STATUS_UNKNOWN, SIGNATURE_INVALID, REPLAY_DETECTED, RATE_LIMITED, INTERNAL_ERROR.

Each error includes safe message, retryability, correlation ID, and optional remediation. Do not leak sensitive source details or personal data. Partial responses identify missing sources/categories and must never be labelled complete.
