# Wanger Global Property Network (WGPN)

Federated infrastructure for property identity, official registry interoperability, and trusted cross-border verification.

> One interoperable network. National legal authority remains national.

WGPN connects independently governed official property registries through open, versioned protocols. It is not a global land registry, property marketplace, or replacement for national law.

## Status
**Phase 0 — foundation and feasibility.** Specifications and simulated registries are non-production. No government integration, legal recognition, or production trust framework is claimed.

## Documentation map
- Foundation: [charter](docs/00-foundation/PROJECT_CHARTER.md), [roadmap](docs/00-foundation/ROADMAP.md), [scope](docs/00-foundation/PRODUCT_SCOPE.md), [requirements](docs/00-foundation/REQUIREMENTS_REGISTER.md), [glossary](docs/00-foundation/GLOSSARY.md), [future backlog](docs/00-foundation/FUTURE_BACKLOG.md)
- Architecture: [overview](docs/01-architecture/ARCHITECTURE.md), [property identity](docs/01-architecture/PROPERTY_IDENTITY_MODEL.md)
- Protocol: [overview](docs/02-protocol/PROTOCOL_OVERVIEW.md), [verification semantics](docs/02-protocol/VERIFICATION_SEMANTICS.md), [errors](docs/02-protocol/ERROR_MODEL.md), [conformance](docs/02-protocol/CONFORMANCE_AND_COMPATIBILITY.md)
- Data and standards: [standards register](docs/03-data-interoperability/STANDARDS_REGISTER.md), [data governance](docs/03-data-interoperability/DATA_GOVERNANCE.md)
- Trust and security: [threat model](docs/04-trust-security/THREAT_MODEL.md), [cryptography](docs/04-trust-security/CRYPTOGRAPHY_AND_KEY_MANAGEMENT.md), [privacy and abuse](docs/04-trust-security/PRIVACY_AND_ABUSE.md)
- Governance/legal: [jurisdiction model](docs/05-governance-legal/JURISDICTION_MODEL.md), [jurisdiction profile template](docs/05-governance-legal/JURISDICTION_PROFILE_TEMPLATE.md), [governance and liability](docs/05-governance-legal/GOVERNANCE_AND_LIABILITY.md)
- Product: [owner-authorised verification](docs/06-product-experience/OWNER_AUTHORIZED_VERIFICATION.md), [roles and flows](docs/06-product-experience/USER_ROLES_AND_FLOWS.md)
- Engineering: [reference implementation](docs/07-platform-engineering/REFERENCE_IMPLEMENTATION.md), [operations](docs/07-platform-engineering/OPERATIONS_AND_SRE.md)
- Strategy/research: [business model](docs/08-commercial-strategy/ECOSYSTEM_AND_BUSINESS_MODEL.md), [landscape](docs/09-research-and-validation/COMPETITIVE_LANDSCAPE.md), [country selection](docs/09-research-and-validation/COUNTRY_SELECTION_FRAMEWORK.md), [pilot readiness](docs/09-research-and-validation/PILOT_READINESS_CHECKLIST.md), [risk register](docs/09-research-and-validation/RISK_REGISTER.md), [evidence register](docs/09-research-and-validation/RESEARCH_EVIDENCE_REGISTER.md), [open questions](docs/09-research-and-validation/OPEN_QUESTIONS.md)
- Decisions: [ADR index](docs/adr/README.md)
- Working demo: [prototype guide](prototype/README.md)

## Non-negotiable principles
1. Official national or otherwise legally designated sources remain authoritative.
2. WGPN does not create, transfer, or guarantee property rights.
3. No central global database of owners or title records.
4. Consent is not proof of ownership or authority to sell.
5. Every result states source, scope, timestamp, freshness, and limitations.
6. Privacy, data minimisation, accessibility, and security are foundational.
7. Reuse existing standards and official integrations wherever possible.

## Run the synthetic prototype
From the repository root: `python -m unittest discover -s prototype/tests -v`

The demo uses HMAC only for local tamper-detection illustration. Its in-memory replay guard is not production-ready. GitHub Actions runs the unit suite and a demo smoke test for relevant changes.
