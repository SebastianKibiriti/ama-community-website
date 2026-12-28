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

## Geographic data sourcing policy

Use a source hierarchy based on the authority relevant to each geographic attribute. Do not treat one dataset as authoritative for every field.

### Primary sources and precedence

1. **Municipal boundaries, municipality names and codes — Municipal Demarcation Board (MDB).** Use the latest published MDB municipal boundary dataset and municipal profiles as the authoritative reference for province, district and local municipality boundaries, names and codes. Record the dataset's effective/vintage date as well as the retrieval date. Do not use an older boundary layer simply because it is easier to download.
2. **Standardised official geographical names — South African Geographical Names Council (SAGNC).** Use the latest available approved geographical names database to establish official standardised names and spelling where a name is covered. The database currently linked by DSAC is dated 2024-03-01; check for a newer release before each register build. SAGNC is a naming authority, not a guarantee that every locally used town or settlement is listed.
3. **Town and settlement inventory/classification — latest adopted municipal Integrated Development Plan (IDP) and Spatial Development Framework (SDF).** Use the relevant local municipality's most recent adopted IDP and SDF to identify towns, urban nodes, rural service centres and settlements within its jurisdiction. Prefer adopted/final documents over drafts. Use the district IDP/SDF for cross-municipal context, not to override the local municipality's jurisdiction.
4. **Other current government sources — corroboration and gap-filling.** Provincial planning documents, government spatial datasets and official municipal service-delivery records may provide additional evidence. Record the issuing body and date; do not silently elevate an unverified third-party list to an official source.
5. **Stats SA — historical discovery and cross-check only.** Census Main Places/Subplaces can reveal older names or candidate places that are absent from newer documents. They are not the primary current town inventory and do not determine current municipal assignment. Subplaces must never be imported as a hierarchy tier.

### Attribute-specific conflict rules

- MDB decides the current municipal boundary and municipality code.
- SAGNC determines the standardised official name when it has an approved entry for that geographical feature.
- The latest adopted municipal IDP/SDF provides local evidence about whether a named place functions as a town, urban node, rural service centre or settlement.
- A name appearing in an IDP does not automatically qualify as a separate town-level register record. Confirm its geographic identity, role and location; otherwise retain it as a candidate or alias for review.
- If sources disagree, preserve both source claims and mark the candidate unresolved. Do not invent a reconciliation or assign a place to a municipality based only on a historical Stats SA field.
- Resident-entered names and pins can help discover aliases or candidate places, but cannot by themselves create an approved town or change municipal boundaries.

### Provenance required for every imported candidate

Store the source owner/name, dataset or document title, source URL, layer/document section or feature ID, source vintage/publication date, retrieval date, original name, proposed register name, municipality crosswalk, classification evidence and verification status. Keep raw source records separate from approved AMA register records. Recheck for newer MDB datasets, SAGNC releases and municipal plans whenever a municipality is refreshed.

### Official source links

- MDB Spatial Knowledge Hub (municipal profiles, current boundary datasets and GIS downloads): https://spatialhub-mdb-sa.opendata.arcgis.com/
- MDB main website and demarcation information: https://www.demarcation.org.za/
- DSAC / South African Geographical Names Council — approved names and database download: https://www.dsac.gov.za/SAGN_Process
- Ingquza Hill Local Municipality — IDP documents: https://www.ihlm.gov.za/idp/
- Ingquza Hill Local Municipality — SDF and planning information: https://www.ihlm.gov.za/
- OR Tambo District Municipality — IDP documents: https://ortambodm.gov.za/
- Stats SA Census 2011 Main Places (historical discovery only): https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/3
- Stats SA Census 2011 Subplaces (historical discovery only; not a hierarchy tier): https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/1

## Import workflow

The importer must stage source data only; it must not write to n8n, activate an area or create memberships. The existing `import_stats_sa_places.py` utility is a legacy Stats SA discovery helper, not the canonical current register importer. It may be used to surface historical candidate names for cross-checking, but its output must not be loaded directly as the current town register.

The register-building process should separately retrieve the latest MDB boundary/municipality data, the latest SAGNC approved-name database, and the latest adopted local-municipality IDP/SDF. Preserve each source's provenance, crosswalk candidate places to current MDB boundaries, resolve classifications, and only then prepare approved town records.

Keep staging data separate from the approved AMA register. Do not import Stats SA Subplaces as hierarchy records.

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
