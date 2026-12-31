# Conformance and Compatibility
A node is not interoperable merely because it can exchange JSON. It must preserve meaning, policy, trust, and error semantics.

## Conformance suites
- Schema validation for each supported protocol version.
- Request lifecycle, expiry, nonce, and audience binding.
- Jurisdiction/profile and identifier namespace validation.
- Result-state and partial-result semantics, including no-match scope.
- Adapter contract: reject unrequested fields, malformed payloads, and invalid timestamps; distinguish timeout, unavailable, and no-match.
- Signature validation and trust status handling.
- Negative cases: replay, substitution, downgrade, invalid issuer, stale response, unavailable source.
- Adapter mapping fixtures and semantic-loss assertions.
- Privacy tests: minimisation, purpose enforcement, log redaction, anti-enumeration.
- Compatibility tests across supported versions.

## Certification record
Record implementation name/version, operator, jurisdiction profile version, protocol versions, test suite version, passed/failed tests, exclusions, test date, assessor, and expiry/review date.

## Compatibility
Minor versions may add optional fields only under documented rules. Major versions may break wire or semantic contracts and require migration. Unknown critical fields must fail safely. Never silently reinterpret legal terms.