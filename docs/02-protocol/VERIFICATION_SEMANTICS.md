# Verification Semantics
Every result must state: person identity and assurance; resolved property type/reference; official source and authority; exact fact checked; representation/authority checks actually performed; encumbrance categories searched and coverage gaps; source-effective/query/issue timestamps; jurisdictional legal effect.

## Outcome rules
- VERIFIED_MATCH requires a resolved identifier, a valid response from the declared source, and all requested fields returned within the declared query scope.
- PARTIAL_RESULT applies when a record is found but any requested field or required source category is missing, unavailable, redacted, or not queried.
- NO_MATCH_WITHIN_SCOPE is permitted only when the authoritative source explicitly reports no match for the resolved identifier and the exact declared scope. It is not proof of no rights or restrictions elsewhere.
- INCONCLUSIVE applies when the source cannot distinguish match from non-match, including unresolved ambiguity.
- STALE_RESULT is determined by the jurisdiction/source-specific freshness policy, never by a universal hard-coded age.
- AUTHORITY_NOT_VERIFIED must be used when registry facts are available but the legal authority of a seller, agent, representative, or signatory has not been established.
- SOURCE_UNAVAILABLE, ACCESS_DENIED, CONSENT_REQUIRED, and TRUST_VALIDATION_FAILED must not be presented as property findings.

Never collapse these distinctions:
- Identity authenticated is not ownership established.
- Registered proprietor is not necessarily sole owner.
- Owner is not necessarily authorised seller.
- Consent is not proof of ownership.
- No entry found is not proof no restriction exists.
- Valid signature is not proof source data is true.
- Fresh response is not proof no later event occurred.
- Official extract is not automatically a title guarantee or legal advice.

Prefer wording: “The source registry returned X as the registered proprietor at [time]” over “This person owns the property”, unless local law supports the latter.

## Demo boundary
The Phase 0 prototype implements only VERIFIED_MATCH, PARTIAL_RESULT, and NO_MATCH_WITHIN_SCOPE against synthetic adapters. It does not implement legal authority checks, production trust validation, or source-specific freshness assessment. Unsupported states must not be inferred from its demo output.