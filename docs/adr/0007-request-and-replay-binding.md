# ADR 0007: Request Binding and Replay Controls
Status: Accepted for reference-prototype direction. Date: 2026-12-31.

A response integrity check must bind the full canonical request, not merely request ID and audience. Requests carry a nonce and bounded lifetime. A registry node rejects repeated nonces within the relevant replay window. The local prototype uses an in-memory set only; production requires a durable, bounded, atomic replay-control mechanism and independently reviewed canonicalisation.

This decision does not make the prototype a production protocol or establish source authenticity.