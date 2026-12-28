# Community registration, pin matching and asset subscription policy

## 1. Geographic hierarchy

Use only **Province → District Municipality → Local Municipality → Town**. Initial active coverage is the whole Ingquza Hill Local Municipality (EC153), in OR Tambo District Municipality. Lusikisiki is the rollout starting point, not the coverage boundary; include Flagstaff and the rest of Ingquza Hill's town-level destinations.

Do not create neighbourhood, suburb, township, village or sub-place child tiers. Such names may be searchable aliases or town-level labels where source evidence supports that treatment, but they are not another level in the hierarchy. Internal spatial routing zones are technical indexes, not geographic entities.

Other municipalities remain metadata-only and waitlist-enabled until demand justifies expansion.

## 2. Onboarding and pin matching

1. Ask the resident for their town in natural language.
2. Invite them to share a WhatsApp location pin. A home pin or nearby public corner/landmark pin is acceptable. The pin is optional.
3. Explain why the pin is requested: to identify likely municipality/town and find relevant nearby water points and alerts.
4. If a pin is shared, perform point-in-polygon lookup against current municipal boundaries and a verified town-level spatial dataset. Calculate a likely municipality/town candidate and show it to the resident for confirmation.
5. If the point is near a boundary, outside known town geometries, or the source is incomplete, do not silently assign. Ask for the town name or offer waitlist/unresolved handling.
6. If no pin is shared, use normalized exact, alias and fuzzy matching on approved town names. Return up to three credible choices.
7. Create active membership only after the resident confirms an active Ingquza Hill town.
8. A pin does not itself prove residence, establish membership, or subscribe the resident to any asset.

## 3. Pin data protection

- Obtain explicit consent before storing a location pin; record purpose, consent version and timestamp.
- Store the pin separately from the town register and public water-point locations.
- Store the minimum precision needed. Keep precise coordinates access-restricted; use rounded coordinates or a derived spatial cell/zone for routine routing.
- Never expose resident pins or coordinates to other residents or in public reports.
- Let residents replace or revoke/delete their pin. On revocation, remove precise coordinates and retain only non-identifying derived data if necessary and lawful.
- A resident may decline pin sharing and still register by town name and subscribe to taps by code.

## 4. Water-point identity and direct subscriptions

The existing `water_points` table remains the asset register. Give every active asset a stable, unique, human-readable code (for example, `TAP-04`) and retain its own coordinates/location.

Residents explicitly subscribe using a displayed tap list, a short code typed in WhatsApp, or a QR code that resolves to the code. Validate the code against an active water point before saving. Create one subscription per resident + water point; repeated requests update the existing subscription rather than duplicate it.

Residents can subscribe to multiple taps, unsubscribe, and choose alert categories. A pin can recommend nearby taps but never creates a subscription automatically.

## 5. Distance-aware alert routing

Priority order:
1. **Explicit watched asset:** send its relevant alerts according to the resident's selected preferences, regardless of distance.
2. **Nearby/general alert:** use the resident's confirmed pin or derived zone to rank and route notices for nearby assets.
3. **Distant unselected asset:** suppress ordinary proximity-based notices when a closer relevant water point is confirmed working, unless the resident explicitly watches the distant asset.

Safety exceptions:
- Never suppress contamination, emergency, safety or municipality-wide service notices solely because a closer tap is working.
- Never suppress an explicit watched-asset alert because another tap is closer.
- Do not treat one unverified or stale report as proof that a closer tap is working. Apply existing multi-resident validation, confidence and freshness rules.
- If there is no pin, use explicit subscriptions and confirmed town; do not guess distance.

Distance bands/thresholds must be configurable and locally tested. Calculate distances using a documented geodesic method; avoid hardcoded universal thresholds. When a resident watches several taps, route each watched asset's alerts independently.

## 6. Out-of-area waitlist

1. Explain that AMA Community is not operating in the resident's municipality yet.
2. Offer waitlist registration, not active membership.
3. Confirm the municipality if a credible candidate exists. A pin can assist but must not be used to silently guess a municipality.
4. Deduplicate by resident + requested municipality; update last-request time on repeats.
5. Ask separately for opt-in to (a) launch notification and (b) progress updates. Record each consent and allow withdrawal.
6. Explain that waitlist registration does not create membership or operational tap alerts.
7. Notify only opted-in residents when their area is launch-ready; prevent duplicate invitations.

## 7. Demand reporting

Aggregate unique waitlisted residents by municipality. Town-level demand can be shown where the resident has provided a clear town. Track unique residents, total requests, launch/progress opt-ins, first/latest request dates and confirmed/unresolved geography. Use unique demand and geographic clustering to prioritise expansion, not repeated messages.

## 8. Geographic source authority and conflict handling

Use the following sources according to the attribute they govern:

1. **MDB:** authoritative source for current province, district/local municipality names, codes and municipal boundaries. Use the latest published boundary dataset and record its vintage/effective date and retrieval date.
2. **SAGNC:** primary source for standardised official geographical names and spelling where an approved entry exists. Check the DSAC page for a newer approved-name database before each refresh; the currently linked complete database is dated 2024-03-01. Its absence of a name does not prove that a local town or settlement does not exist.
3. **Latest adopted municipal IDP and SDF:** primary local evidence for town names, urban nodes, rural service centres and settlement roles within the municipality. Prefer adopted/final plans to drafts. Use district plans for context, not to override local municipal jurisdiction.
4. **Other government spatial/planning sources:** corroborate and discover gaps, retaining issuer, date and evidence.
5. **Stats SA Census place layers:** historical discovery and cross-check only. They do not determine current municipality assignment or provide the primary current town inventory. Subplaces are not a hierarchy tier.

MDB controls municipal assignment; SAGNC controls standardised official naming when covered; municipal planning documents support local place inventory and classification. A place named in an IDP is not automatically a town-level record. If evidence conflicts or classification is unclear, keep the candidate unresolved/staged rather than guessing. Resident-entered names and pins can suggest aliases or candidates but cannot create approved geography.

For every source-derived candidate, retain source owner, title, URL, layer/feature ID or document section, source vintage/publication date, retrieval date, original name, proposed register name, municipality crosswalk, classification evidence and verification status. Keep raw candidates separate from approved town records.

## 9. AI and matching

Local spatial lookup and fuzzy matching are primary. AI is fallback-only and may rank existing approved town candidates; it cannot invent towns, aliases, municipality assignments or boundaries. Resident confirmation is required before membership. Preserve unresolved input rather than making a low-confidence assignment.

## 10. Workflow staging

This policy updates the data model and product rules only. Do not modify active n8n workflows until the revised tables/fields are agreed and implemented. Workflow changes will then be staged separately for pin capture, town confirmation, TAP-code/QR subscriptions and distance-aware alert routing.
