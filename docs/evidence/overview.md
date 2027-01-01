# M3 evidence: public-place catalogue and QR-menu domain

**Pack ID:** M3-EVIDENCE-PLACE-QR-001 · **Pass:** P01 · **Date:** 2026-12-23

## Executive finding

Do not build another QR generator. ValGuide already provides QR rendering, branded QR management, a stable short-link registry/resolver and open analytics. AppMuseus independently demonstrates localized per-exhibition/per-piece QR destinations, downloadable SVGs, an audio-description variant, legacy redirects and separated QR-scan statistics. The gap for a QR-menu offering is the domain and integration layer: canonical venue identity, menu/content model, stable destination types, provenance, and optional POS adapters.

P01 is a research and requirements deposit. It does not implement restaurant menu management, cart, checkout, payment, POS synchronization or a public PlaceAtlas deployment.

## Participating repositories

| Repository | License | Existing capability | Decision |
|---|---|---|---|
| [ValGuide](https://github.com/hsoliwal/valguide) | AGPL-3.0-only | QR render/export, org/tour/stop branding, short links, redirect, analytics and scanner UI | Primary QR/link foundation |
| [AppMuseus](https://github.com/hsoliwal/appmuseus) | MIT | Localized exhibition/piece QR routes, SVG downloads, audio-description variant, redirects and scan statistics | Secondary reference; no ValGuide code copied |

A previous repository path audit did not identify a dedicated QR subsystem in audioguide-app or omeka-s, but those projects were not revalidated in P01. The write scope is limited to the two codebases with directly evidenced QR/content responsibility. Other unrelated repositories in the account portfolio are intentionally untouched. A dedicated PlaceAtlas repo was not found; PlaceAtlas is the workstream name.

## AppMuseus implementation evidence

- routes/web.php defines /qr/exposicio/{id}/{idioma} and /qr/peca/{id}/{idioma}.
- ExposicioController::downloadQr and PecaController::downloadQr generate 500-pixel SVG output.
- Piece QR destinations support ?qr=1; the -ad variant adds ad=1 for audio description.
- Incoming QR requests can use a saved locale and are recorded as qr_scan, distinct from visits and legacy redirects.
- Estadistica filters known bots/previews, deduplicates session events over 30 minutes, uses a visitor-ID fallback over five minutes and hashes IP using the application key.
- HandleRedireccions caches legacy mappings for five minutes and marks destination hits as redirects.
- Admin pages generate previews and QR URLs; view scripts contain SVG-to-PNG and clipboard flows.

These are static source findings; they do not establish physical scan reliability, privacy/legal sufficiency, production deployment or visitor usage.

## ValGuide foundation and gap

The inspected short-link enum is tour, stop, campaign, external and landing_page. The link table includes a unique code, typed target columns, JSONB target payload, open count and last-opened time. Daily stats are stored separately. QR branding has organization, tour and stop scopes. The public resolver caches the destination, tracks link opens and isolates analytics failures from redirect handling.

The inspected schema has no explicit venue, table, menu or menu_item target. No menu/cart/order data model was identified in the QR-focused path inventory. Extend the existing substrate additively only after deciding typed columns versus validated target payload and after migration/compatibility tests. Do not create a parallel QR renderer, short-code store, branding hierarchy or scan counter.

## Proposed architecture boundary

    PROVIDER ADAPTERS: Places / OSM / institutional CMS / POS menu APIs
                                  |
                                  v
    CANONICAL CATALOGUE: Organization -> Venue/Place -> Zones/Tables
                        Collections/Tours/Exhibitions -> Menus/Categories/Items
                        Variants/Modifiers/Assets/Locales/Published snapshots
                                  |
                                  v
    EXISTING IDENTITY + QR: one short-link registry -> resolver -> QR renderer
                            stable printed URL; published destination resolved server-side
                                  |
                                  v
    VISITOR WEB: venue / content / menu pages, locale and accessible variants
                                  |
                                  +---- OPTIONAL COMMERCE ----+
                                  | cart -> revalidate -> POS |
                                  +---------------------------+
                                  |
                                  v
    PRIVACY-MINIMIZED ANALYTICS: scan / open / redirect / view / order

Printed QR contains a stable URL/code, not a menu payload or mutable price. A menu edit should not require a reprint. Browsing must work without POS credentials/payment setup. Orders require server-side price/availability revalidation and idempotency.

## Entity boundaries

| Entity | Responsibility | Do not conflate with |
|---|---|---|
| Organization | Tenant, authorization and branding | Physical venue or menu |
| Venue / Place | Stable physical location | External provider record or URL slug |
| Zone / Table | Sub-location or seating context | QR image identity |
| Collection / Tour / Exhibition | Public content grouping | POS order |
| Menu / Category / Item | Customer-facing catalogue | Provider SKU as sole identity |
| Variant / Modifier | Configurable item structure | Mutable price snapshot |
| Short link | Stable routable identity and lifecycle | QR image or business record |
| QR image | Encoded locator presentation | Authoritative data store |
| POS order | External commercial transaction | Scan/open analytics event |

## Provider and standards constraints

- Google Places: field masks, attribution, place-ID retention and content-storage limits must be explicit. Do not assume restricted provider content can become a permanent copied directory.
- Public OpenStreetMap Nominatim: public endpoint policy sets a one-request-per-second maximum, identifying client requirement, attribution and ODbL obligations. It also requires a switchable service. This does not automatically apply to a self-hosted instance.
- Toast: official menu and order APIs exist, but production access is scoped and partner-gated. No partner account or sandbox request was tested.
- Square: Catalog and Orders APIs expose primitives suitable for an optional adapter. No merchant account, credentials or sandbox was tested.
- WCAG 2.2: test applicable text contrast (SC 1.4.3) and target size (SC 2.5.8) on the actual visitor UI. Those two criteria alone do not establish full conformance.
- GS1 Digital Link: useful when a product identifier such as GTIN anchors the code; it is not a general venue/table/menu routing replacement.

## Stable requirements

| ID | Priority | Requirement | Status |
|---|---:|---|---|
| REQ-CAT-001 | P0 | Canonical place and venue identity | Proposed |
| REQ-CAT-002 | P0 | Source provenance and rights | Proposed |
| REQ-CAT-003 | P0 | Provider freshness and replaceable adapters | Proposed |
| REQ-CAT-004 | P0 | Versioned public content hierarchy | Proposed |
| REQ-CAT-005 | P1 | Localization and accessible variants | Proposed |
| REQ-QR-001 | P0 | Reuse one stable short-link and QR substrate | Proposed |
| REQ-QR-002 | P0 | QR payload is a stable locator, not the menu database | Proposed |
| REQ-QR-003 | P1 | Hierarchical branding with scannability guardrails | Proposed |
| REQ-QR-004 | P1 | Browser-first visitor path and accessible fallback | Proposed |
| REQ-AN-001 | P1 | Privacy-aware scan/open/visit analytics | Proposed |
| REQ-MENU-001 | P0 | Categories, items, variations and modifiers | Proposed |
| REQ-MENU-002 | P0 | Price and availability freshness | Proposed |
| REQ-ORD-001 | P1 | Optional POS/order adapter boundary | Proposed |
| REQ-SEC-001 | P0 | Tenant isolation and redirect safety | Proposed |
| REQ-EVID-001 | P0 | Append-only evidence and artifact verification | Evidence process implemented; application code not implied |

## Validation gates and current status

1. Evidence integrity: local verifier passed six evidence checks (zero failures).
2. Application baseline: ValGuide requires Node >=24/pnpm 10.28.2; AppMuseus uses PHP ^8.2/Laravel 12. Neither full app suite ran in P01.
3. QR/link regression: test existing and proposed target types, code collisions, malformed/unknown/deleted targets, open redirects, cache remapping, tenant boundaries, branding, localization, audio-description variants and analytics failures.
4. Physical QR: print codes; test native cameras and reader apps across size, distance, lighting, glare, wear, contrast and logo/correction combinations. SVG validity is not a scan pass.
5. Menu/provider: use approved sandbox only; test variants/modifiers, freshness, prices/tax/availability, idempotency, retries, webhooks, refunds/voids and provider outages.
6. Accessibility: keyboard/screen-reader plus target size and contrast on the built UI; do not claim full WCAG from a subset.

The structured ledger contains six evidence-pack tests marked passed and 26 application/manual/integration scenarios marked not run. No CI, device scan, POS call or production deployment is claimed.

## Pitch claim boundaries

Source-inspection-supported: ValGuide has QR/link infrastructure; AppMuseus has localized QR-to-content paths and scan statistics. Qualified inference: primary QR-menu gap is domain integration, not another QR generator. Official docs establish potential API primitives, not working Square/Toast integration.

Do not claim live POS sync, checkout/payment, scan success rate, conversion, revenue lift, cost savings, allergen/nutrition correctness, production scale, legal approval or full WCAG conformance. Each future claim needs source IDs and a test-result ID.

## Risks and decisions

- Provider retention/redistribution: provenance and field-level rights.
- Public Nominatim service policy: throttling, client identity, attribution and switchability.
- Stable QR lifecycle: remap safely, bound cache staleness and define tombstones.
- Scannability: validate contrast/quiet-zone/logo bounds and print test.
- Analytics privacy: minimize data, define consent/retention/access and scrub logs.
- Stale menu data: revalidate before order commit and use idempotency.
- Tenant isolation: authorize lookup, branding mutation and order boundaries.
- Allergen/nutrition: source, verifier, timestamp and owner sign-off.
- AGPL/MIT boundary: no cross-repository code copy in P01.
- Toast partner onboarding/scopes: explicit dependency.

ADR-001 to ADR-005: reuse one QR/link layer; stable QR payloads; canonical IDs separate from provider IDs; browsing independent from POS order/payment; preserve license boundaries.

## Evidence protocol

IDs are append-only and never recycled. Corrections add a new event with an explicit supersession pointer; earlier sources, observations, tests and claims remain. Each run should record command/procedure, environment, commit SHA, synthetic fixtures, timestamp, result, sanitized evidence link and reviewer. Do not commit secrets, tokens, cookies, personal data, provider account identifiers or local paths.

The cross-project P01 archive is incomplete. Its stored copy has 10,809 bytes. The [original manifest](./manifest.json) expects 219,912 bytes and a different SHA-256 digest. The full 56-event history and the other archive-only materials remain unverified. The [local evidence index](./README.md) links the standalone registries, three SVG diagrams and the [append-only log](./evidence-log.jsonl). The log contains the original seven events and a later archive correction.
