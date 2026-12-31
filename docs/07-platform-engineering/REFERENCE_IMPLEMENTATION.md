# Reference Implementation Strategy
Start with a modular monolith: protocol models/validators; jurisdiction profile loader; registry adapter interface; trust/signature verifier; request policy; audit interface; API; conformance runner.

Possible tools, not commitments: Python or TypeScript; OpenAPI/JSON Schema; PostgreSQL for operational metadata only; Redis only if measured need; OpenTelemetry after privacy review; containers for reproducible tests.

Keep domain logic independent of web framework and database. Adapters are replaceable. Avoid vendor lock-in and blockchain unless a documented multi-party governance requirement proves it materially improves the design.

Quality gates: unit, contract, integration, conformance, property-based, fuzz, security, privacy, accessibility, dependency, and reproducibility tests.
