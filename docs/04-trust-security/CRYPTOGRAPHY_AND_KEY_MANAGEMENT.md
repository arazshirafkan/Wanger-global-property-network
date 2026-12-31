# Cryptography and Key Management
Production requirements: vetted asymmetric signatures; canonical message encoding and domain separation; signatures covering protocol version, request/correlation IDs, issuer, audience, jurisdiction, source, result, timestamps, and schema digest; protected private keys; enrolment/proof of possession; rotation/revocation/compromise response; authenticated trust metadata; algorithm agility; separate transport, signing, and admin credentials.

TLS alone is not portable evidence after delivery. A signature alone does not establish legal authority or source truth. A public key from an untrusted directory is not a trust anchor.

Prototype warning: local demo uses HMAC-SHA256 with shared secret to demonstrate tamper detection. It is not the proposed inter-organisational production trust model. Never reuse demo secrets/code in production.
