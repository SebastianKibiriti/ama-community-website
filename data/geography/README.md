# AMA Community Geographic Register — Demand-led rollout

## Rollout decision
The first operating area is the **whole of Ingquza Hill Local Municipality (EC153)** in **OR Tambo District Municipality**, Eastern Cape. Lusikisiki is the starting point, not the boundary of the pilot. Coverage must include Flagstaff and rural settlements across the municipality.

Hierarchy: Country → Province → District / Metropolitan Municipality → Local Municipality → Main place / town → Sub-place / neighbourhood / township / village / settlement. A sub-place links to its parent main place where the source supports that relationship.

## Demand-led expansion
Do not build or activate a complete Eastern Cape or national directory now.
- Fully prepare and validate Ingquza Hill.
- Keep other municipalities as lightweight metadata only (name, code, district, province and activation state), not populated community directories.
- Residents outside active areas can join a geographic waitlist, not an operational community.
- Capture entered place, nearby town/landmark, confirmed requested municipality/area when possible, notification choices, consent timestamp and waitlist status.
- Ask separately for opt-in to (1) launch notification and (2) progress updates. Both can be withdrawn.
- Deduplicate by resident + requested municipality/area so repeated messages do not inflate demand.
- Report unique waitlisted residents by municipality and, where known, town/community. Use this demand to prioritise future expansion.

Area states: active, waitlist_open, researching, building, testing, launch_ready, paused.

## Ingquza Hill seed inventory
Municipal sources identify **Lusikisiki** and **Flagstaff** as the two main towns/urban nodes. The municipality's 2024/25 annual report lists examples: Newtown and Nkululekweni (townships); Dubana, Siphaqeni and Ngobozana (rural settlements); Katilumla (informal settlement). These are seed references, not an exhaustive list. Include every source-derived main place/sub-place mapped to Ingquza Hill after current-boundary validation.

## Sources and quality
Stats SA Census 2011 Main Places/Subplaces are a historical place-name inventory, not a current completeness guarantee. Its municipality fields are historical and must be crosswalked to current MDB geography before records are approved. Preserve source ID, vintage and evidence on every record.

- Stats SA Main Places: https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/3
- Stats SA Subplaces: https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/1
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
Keep staging data separate from the approved AMA register.

## n8n data model
See register_schema.json. It adds municipality/source tables, community hierarchy/provenance fields, aliases, area activation states, and an area waitlist. Existing resident, membership, conversation, reporting and notification tables must be preserved. The waitlist is not membership.

## Matching and waitlist rules
- Natural-language entry; local normalization/fuzzy matching first.
- Return up to three credible approved candidates for active Ingquza Hill.
- Require resident selection before membership.
- For inactive areas, offer waitlist registration, not membership or operational alerts.
- Never attach an uncertain place to a guessed municipality; preserve unresolved text.
- AI is fallback-only and can rank existing approved candidates, never invent geography.
- Send launch/progress messages only with the corresponding recorded opt-in.

## Status
Foundation only. Next: stage Ingquza Hill source records, crosswalk to current MDB boundaries, validate full municipal coverage, import to n8n Data Tables, then build active-area join and inactive-area waitlist as a separate test workflow.
