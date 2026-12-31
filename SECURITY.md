# Security Policy
Scope: WGPN specifications, reference implementations, test fixtures, and deployment guidance.
Report vulnerabilities privately through GitHub's private vulnerability reporting where available. Do not include real property-owner data or identity documents in public issues.
Design principles: authenticate peers; authorise each request; bind signatures to request, audience, source, schema, and timestamps; prevent replay and substitution; minimise personal data; rotate and revoke keys; audit trust changes.
The local prototype uses HMAC only to demonstrate message integrity. It is not a production signature scheme, key-management design, or proof of registry authenticity. Production requires vetted asymmetric cryptography, protected keys, and independent review.
