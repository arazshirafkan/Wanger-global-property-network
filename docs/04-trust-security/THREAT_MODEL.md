# Threat Model
## Assets
Registry integrity/availability; identity and authority assertions; property references; consent; response authenticity; trust directory; keys; audit; continuity; user understanding.

## Adversaries
Fraudulent sellers, impersonators, malicious insiders, compromised clients/gateways, rogue adapters, compromised identity providers, malicious relying parties, supply-chain attackers, denial-of-service actors.

## Threats
Forged/replayed responses; substitution of property/person/jurisdiction/source/recipient; stolen owner account; forwarded consent link; misuse of delegation; stale or partial data shown as complete; signing-key/directory compromise; adapter semantic manipulation; enumeration; cross-border profiling; outages; downgrade/parser differential.

## Controls
Request-bound signatures; nonces/expiry; peer authentication; purpose-bound authorisation; least privilege; rate limits and anti-enumeration; source-specific freshness; signed trust metadata; key rotation/revocation; tamper-evident audit; dependency scanning; incident response; independent penetration tests.

A valid signature proves a key signed a message and it was not changed under that scheme. It does not prove source authority, data truth, ownership, or authority to sell.

Required before pilot: threat-model review, DPIA, cryptographic review, secure design review, penetration test, supply-chain review, operational readiness.
