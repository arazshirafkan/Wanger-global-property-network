# Local Two-Registry Demonstrator

Local synthetic data only. It demonstrates one WGPN request translated into two different native schemas, explicit WGPN-ID-to-native-ID mapping, normalised response concepts, request-bound integrity tags, replay rejection, and tamper detection.

It does NOT connect to any government registry, prove legal ownership/authority, implement production identity, provide production cryptography/privacy compliance, or assess freshness policy.

Requires Python 3.11+. Run from repository root:

```bash
python -m unittest discover -s prototype/tests -v
python -m prototype.wgpn_demo
```

HMAC-SHA256 is a local teaching mechanism only. The in-memory nonce set is also demonstration-only. Production requires independently governed asymmetric signatures, authenticated trust metadata, durable bounded replay protection, a reviewed trust framework, and source-specific freshness policies.

All sample names, jurisdictions, IDs, and records are fictional.
