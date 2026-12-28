# AMA Community Geographic Register — Demand-led rollout

## Rollout scope and simplified hierarchy

The first operating area is the **whole of Ingquza Hill Local Municipality (EC153)** in **OR Tambo District Municipality**, Eastern Cape. Lusikisiki is the starting point, not the boundary of the pilot. Coverage must include Flagstaff and all eligible town-level destinations across the municipality.

The hierarchy is deliberately limited to:

**Province → District Municipality → Local Municipality → Town**

Do not create neighbourhood, suburb, township, village or sub-place child tiers. Such names may be retained as searchable aliases or town-level labels only where source evidence supports that treatment; they must not create another hierarchy level. Coordinates and routing zones are technical spatial indexes, not hierarchy levels.

## Demand-led expansion

Do not build or activate a complete Eastern Cape or national town directory now.
- Fully prepare and validate Ingquza Hill.
- Keep other municipalities as lightweight metadata only (name, code, district, province and activation state), not populated town directories.
- Residents outside active areas can join a geographic waitlist, not an operational community.
- Capture entered place, nearby town/landmark, confirmed requested municipality where possible, notification choices, consent timestamp and waitlist status.
- Ask separately for opt-in to (1) launch notification and (2) progress updates. Both can be withdrawn.
- Deduplicate by resident + requested municipality so repeated messages do not inflate demand.
- Report unique waitlisted residents by municipality. Town-level demand can be shown where residents provide a clear town name.

Area states: active, waitlist_open, researching, building, testing, launch_ready, paused.

## Pin-based location matching

At onboarding, invite the resident to share a WhatsApp location pin. A home pin or nearby public corner/landmark pin is acceptable. Sharing is optional; residents who decline can still register by town name.

Use a pin to:
- resolve a likely municipality and town using current boundary and town spatial data;
- map coordinates to an internal routing zone for nearby-asset lookups;
- calculate proximity between the resident's chosen reference point and registered water points;
- recommend nearby water points for the resident to explicitly watch.

A pin is supporting location evidence, not automatic consent to join a town or subscribe to assets. Ask the resident to confirm the proposed municipality/town. Never silently assign an ambiguous boundary match. Store the resident's chosen reference pin separately from public water-point coordinates.

Privacy and retention:
- Obtain clear consent before collecting/storing a pin; explain its use for local matching and relevant nearby alerts.
- Store only the precision needed for routing. Prefer a derived zone/cell and rounded coordinates for routine use; restrict access to precise coordinates.
- Do not publish resident coordinates or expose them to other residents.
- Record capture time, consent purpose/version and revocation. Provide a way to replace or delete the pin.
- A resident can use town-name matching without a pin and can still explicitly subscribe to a tap by code.

Routing zones (for example, geohash/H3 cells or municipality-clipped proximity bands) are internal spatial groupings. They do not appear in the public geographic hierarchy and must not be manually maintained as neighbourhood buckets.

## Direct water-point subscriptions

The existing `water_points` table is the asset register. Add a stable, unique public code such as `TAP-04` to each active water point. Residents can select a nearby tap from a list, reply with its short code, or scan its QR code.

A successful explicit “watch this tap” action creates a `water_point_subscriptions` record. A location pin alone never subscribes a resident. Residents can watch multiple taps, stop watching a tap, and choose alert types.

## Alert relevance and distance rules

1. Always send alerts for an asset the resident explicitly watches, subject to their alert preferences.
2. Use pin-to-asset distance to rank suggested assets and route non-subscription, general nearby notices.
3. For broad local notices, suppress irrelevant distant-asset notices when a closer relevant water point is confirmed working, unless the resident explicitly watches the distant asset.
4. Never suppress an explicit watched-asset alert because a closer tap is working.
5. Never suppress critical safety, contamination, emergency or municipality-wide service notices solely on distance.
6. If the resident has no pin, rely on explicit subscriptions and their confirmed town.
7. Do not treat one unverified or stale report as proof that a closer tap is working. Apply existing report validation/confidence and freshness rules.

Use a documented geodesic distance method. Thresholds must be configurable and locally tested; do not hardcode a universal near/far distance before checking local settlement patterns.

## Ingquza Hill seed inventory

Municipal sources identify **Lusikisiki** and **Flagstaff** as the two main towns/urban nodes. The municipality's 2024/25 annual report lists examples: Newtown and Nkululekweni (townships); Dubana, Siphaqeni and Ngobozana (rural settlements); Katilumla (informal settlement). These are seed references, not an exhaustive list of town-level records. Do not import them as a lower-level hierarchy. Confirm whether each is an independently recognised town-level destination or an alias/local name before adding it.

## Sources and quality

Stats SA Census 2011 Main Places/Subplaces are a historical place-name inventory, not a current completeness guarantee. Use Main Places for the town-level starting inventory; do not import Subplaces as a hierarchy tier. Historical municipality fields must be crosswalked to current MDB geography before records are approved. Preserve source ID, vintage and evidence on every record.

- Stats SA Main Places: https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/3
- Stats SA Subplaces (reference only; not a hierarchy tier): https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/1
- MDB municipal boundaries: https://www.demarcation.org.za/municipal-boundaries/
- MDB data portal: https://dataportal-mdb-sa.opendata.arcgis.com/
- Ingquza Hill Municipality: https://www.ihlm.gov.za/about-us/
- OR Tambo 2025/26 IDP: https://ortambodm.gov.za/download/522/2025-26/24014/integrated-development-planidp-2025-2026.pdf
- Ingquza Hill 2024/25 annual report: https://www.ihlm.gov.za/wp-content/uploads/2026/04/IHLM-ANUAL-REPORT-FOR-2024-2025FY-V1.pdf

## Import workflow

The importer stages source data only; it does not write to n8n, activate an area or create memberships. Run with province and municipality filters, then reconcile historical municipality values to the current MDB layer before loading:

```bash
python3 -m pip install requests
python3 data/geography/import_stats_sa_places.py --province "Eastern Cape" --municipality "Ingquza Hill"
```

Keep staging data separate from the approved AMA register. Use Main Places for town-level records; Subplaces may help discover local names but must not create hierarchy tiers.

## n8n data model

See `register_schema.json`. It adds municipality/source tables, town-only community records, aliases, area activation states, an area waitlist, resident location pins and direct water-point subscriptions. Existing resident, membership, conversation, reporting, water-point and notification tables must be preserved. The waitlist is not membership; a location pin is not a subscription.

## Matching and waitlist rules

- Accept a town name and optionally a WhatsApp location pin at onboarding.
- Use pin coordinates and boundary/spatial lookup to suggest municipality and town; ask the resident to confirm.
- Without a pin, use local normalization/fuzzy matching against approved town names and aliases.
- Return up to three credible town candidates for active Ingquza Hill.
- Require resident selection before membership.
- For inactive municipalities, offer waitlist registration, not membership or operational alerts.
- A pin never automatically subscribes the resident to a water point.
- Require explicit tap selection or code/QR action to create a water-point subscription.
- Never attach an uncertain place to a guessed municipality; preserve unresolved input.
- AI is fallback-only and can rank existing approved candidates, never invent geography.
- Send launch/progress messages only with corresponding recorded opt-in.

## Staged implementation boundary

This update changes documentation and the proposed data model only. Do not change or activate n8n workflows yet. First agree and implement the data tables/fields, then stage workflow changes for pin capture, town confirmation, TAP-code subscriptions and distance-aware alert routing.
