# Risks and decisions

## Risks
- RSK-001 provider data retention/redistribution: provenance and field-level rights.
- RSK-002 public Nominatim policy: throttling, client identification, attribution and switchability.
- RSK-003 printed QR breaks after slug/menu change: stable short URL, cache invalidation and tombstone policy.
- RSK-004 branding harms scanability: contrast, quiet-zone and logo bounds plus printed scans.
- RSK-005 analytics leak data: minimization, consent, retention/access controls and log scrubbing.
- RSK-006 stale price/availability: revalidate at order commit and use idempotency.
- RSK-007 cross-tenant access: authorize target lookup, branding changes and orders.
- RSK-008 allergen/nutrition inaccuracies: named source, verifier, date and owner sign-off.
- RSK-009 AGPL/MIT boundaries: no code copied across projects in P01.
- RSK-010 Toast partner gate: partner approval and scopes must be explicit.

## Decisions
- ADR-001 reuse ValGuide's QR renderer, link registry, resolver, branding and analytics; no parallel QR system.
- ADR-002 QR payload is a stable short URL; destination changes server-side.
- ADR-003 provider IDs/rights live in adapters/provenance; canonical platform IDs remain independent.
- ADR-004 browsing works independently; ordering/payment is optional and adapter-backed.
- ADR-005 respect AGPL-3.0-only and MIT boundaries; reference rather than copy source.
