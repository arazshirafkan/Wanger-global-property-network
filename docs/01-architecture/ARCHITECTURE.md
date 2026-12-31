# Reference Architecture
WGPN is a federation of independently governed nodes. It routes requests and verifies evidence; it does not centralise national title databases.

## Layers
1. Global discovery/trust directory: participant metadata, supported protocol versions, jurisdiction profiles, endpoints, trust status, key metadata, revocation. No personal/property records.
2. Federation routing: select jurisdiction node and record route/policy.
3. National gateway: apply local identity, purpose, consent, access, retention, disclosure rules.
4. Registry adapters: translate WGPN requests into approved source APIs/files/workflows.
5. Official source systems: remain authoritative under local law.
6. Verification/presentation: validate signature, provenance, schema, freshness, and semantics.
7. Relying-party apps: banks, insurers, legal professionals, public bodies, individuals.

## Trust boundaries
Client/edge; directory/gateway; gateway/adapter/source; gateway/identity provider; signer/verifier; operator/admin plane. Each boundary needs authentication, authorisation, validation, monitoring, and explicit failure semantics.

## Data placement
Global services hold directory/protocol metadata. Property and personal data remain at source or jurisdiction gateway wherever feasible. Responses disclose only what the purpose requires.

## Resilience
Directory outage must not corrupt local records. Fail closed for unauthorised requests; return explicit source-unavailable or trust-unknown states. Cached responses retain original timestamps and policy.

## Implementation evolution
Start with a local modular monolith and simulated adapters. Split services only when independent trust, scale, ownership, or regulation requires it. Avoid premature microservices and blockchain.
