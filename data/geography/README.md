# AMA Community Geographic Register

This folder contains the first, source-traceable foundation for the community directory used by WhatsApp registration.

## What this does

- Uses Statistics South Africa's Census 2011 Main Places and Subplaces layers as a **place-name discovery source**.
- Preserves the main-place/sub-place hierarchy and source identifiers.
- Keeps the original 2011 municipality names/codes as historical source attributes, not as proof of current municipal jurisdiction.
- Generates normalized names for inexpensive text matching.
- Keeps source records separate from canonical AMA communities until municipality crosswalks and duplicate relationships are resolved.
- Defines the tables needed for municipality records, communities, aliases, and unmatched resident registration attempts.

## Important data-quality rule

The Stats SA place-name layers are dated **1 July 2011**. Stats SA describes main places as city, town and village names; subplaces can be villages, subvillages, sections, zones, suburbs and other smaller place-name areas. The layer says it uses official names as far as possible but also includes alternative, historic and common names. The exposed fields do not provide a dedicated alias table.

Therefore:

1. An imported row is a **source candidate**, not automatically an approved AMA community.
2. The municipality fields carried by the 2011 layer are retained as historical attributes only.
3. Do not enable resident auto-matching against a row until its current municipality relationship has been crosswalked to an authoritative current MDB municipality record.
4. Do not create official communities from resident-entered text.
5. Do not silently attach a resident when the candidate is ambiguous or the municipality crosswalk is unresolved.

The MDB is the authority for municipal boundaries. Its public material describes the 2024/25 ward delimitation work and the 2026 ward application; ward layers are not a replacement for a current municipal boundary/name register. Check the MDB Spatial Knowledge Hub for the current municipal layer before approving municipality crosswalks.

## Source references

- Stats SA Census 2011 Subplace layer: https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/1
- Stats SA Census 2011 Main Places layer: https://gis.westerncape.gov.za/server2/rest/services/SpatialDataWarehouse/StatsSA_CensusBoundaries/MapServer/3
- MDB municipal boundaries information: https://www.demarcation.org.za/municipal-boundaries/
- MDB Spatial Knowledge Hub / data portal: https://dataportal-mdb-sa.opendata.arcgis.com/

## Generate the source staging file

Requires Python 3.10+ and `requests`.

From the repository root:

```bash
python3 -m pip install requests
python3 data/geography/import_stats_sa_places.py --province "Eastern Cape"
```

This writes:

- `data/geography/generated/stats_sa_places_eastern_cape.csv`
- `data/geography/generated/stats_sa_import_manifest.json`

The importer pages through the ArcGIS REST service and requests attributes only (no polygon geometry). It is safe to rerun; generated files are reproducible staging outputs. It does not write to n8n or activate any WhatsApp workflow.

To stage the whole country, omit `--province`. To choose another output directory, use `--output-dir`.

## Initial pilot scope

Start with the Eastern Cape and the user's target operating area around Lusikisiki / the former Ngquza Hill area. Do not limit the underlying register to one municipality: a resident may describe a village by a nearby town that lies across a municipal boundary. The matcher should search the source directory nationally or regionally, but only return candidates whose current municipality mapping is resolved.

## Data model

See `register_schema.json` for the proposed n8n Data Table columns. Existing tables are retained. In particular, the existing `communities` table is extended rather than replaced.

### Tables to add

- `municipalities`: canonical current municipalities and their official codes/source versions.
- `community_aliases`: alternate names with provenance; aliases are never silently inferred as official names.
- `geographic_sources`: source/version/refresh metadata.
- `community_registration_requests`: unmatched or ambiguous registration attempts and the candidates shown.

### Existing table to extend

- `communities`: add canonical municipality linkage, source record, geographic level, normalized name, source vintage, verification/matching flags and parent-place linkage.

### Matching policy

- Normalize and compare text locally first (case folding, punctuation/spacing cleanup, common prefixes, token and trigram similarity).
- Return at most three candidates.
- Exact source name or a validated alias outranks fuzzy similarity.
- Use the resident's nearby town/landmark only to help rank known candidates; it does not prove the municipality.
- AI may be a fallback to interpret free text and rank existing candidates. It must never invent a place or municipality.
- Resident confirmation means "this is the place I meant"; it does not convert an unresolved source candidate into an approved community.
- If no credible candidate exists, ask for another nearby town/landmark and retain an unmatched request. Do not auto-create a canonical community.

## Status

This is the **register foundation and source importer**, not yet the live WhatsApp join flow. The next step is to generate the Eastern Cape staging CSV, crosswalk municipality assignments to the current MDB register, import approved records into n8n Data Tables, and then connect the registration conversation. The existing active WhatsApp workflow should not be replaced until the new join flow is tested separately.
