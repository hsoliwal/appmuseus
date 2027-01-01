# M3 evidence — AppMuseus QR implementation

**Pack:** `M3-EVIDENCE-PLACE-QR-001` · **Pass:** `P01` · **Captured:** `2026-12-23`

AppMuseus is the second QR-to-content implementation reference: multilingual exhibition/piece routes, downloadable SVG QR codes, audio-description variants, legacy redirects and QR-scan statistics. This deposit records findings and requirements; it does not copy ValGuide application code into this MIT-licensed repository.

## Evidence artifacts

- The cross-project P01 archive is incomplete. Use the local files below. The [correction event](./evidence-log.jsonl) records the size and digest mismatch.
- [Master evidence report](./overview.md)
- [Source register](./sources.json)
- [Requirement ledger](./requirements.json)
- [Test ledger](./tests.json)
- [Pitch-claim ledger](./claims.json)
- [Architecture diagram](./diagrams/architecture.svg)
- [Visitor flow diagram](./diagrams/visitor-flow.svg)
- [Evidence drill-down diagram](./diagrams/evidence-drilldown.svg)
- [Append-only event log](./evidence-log.jsonl)
- [Artifact manifest](./manifest.json)

## Validation boundary

The local evidence-pack verifier passed six checks with zero failures. The Laravel/PHP suite, QR download routes, locale-cookie behavior, POS adapters, accessibility audit and physical device scans were not run in this pass. Do not interpret the evidence-pack test as application or production validation.

P01 adds documentation/evidence only. No application source, schema, routes, secrets, customer data, provider credentials or production configuration were changed.
