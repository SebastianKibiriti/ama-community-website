# Community registration and geographic waitlist policy

## Active-area registration
1. Ask: “Which village or community do you live in?”
2. Accept natural language and nearby-town context.
3. Normalize and fuzzy-match locally against approved Ingquza Hill records and aliases.
4. Return up to three credible matches, showing parent town and municipality where useful.
5. Resident selects a candidate or “None of these”.
6. Create membership only after explicit selection and only inside an active municipality.
7. A score ranks candidates; it is not proof. Never silently assign.

## Initial coverage
The active geography is the **whole Ingquza Hill Local Municipality (EC153)** in OR Tambo District Municipality. Lusikisiki is the rollout starting point, not the coverage boundary. Include Flagstaff and all mapped rural settlements/subplaces inside the municipal boundary. Municipal sources identify Lusikisiki and Flagstaff as the main towns; the annual report names examples including Newtown, Nkululekweni, Dubana, Siphaqeni, Ngobozana and Katilumla. These examples are not exhaustive.

## Out-of-area waitlist
1. Explain that AMA Community is not operating in the resident's area yet.
2. Offer waitlist registration, not active community membership.
3. Ask the resident to confirm the municipality/area if a credible candidate exists. If uncertain, preserve the raw place text as unresolved.
4. Deduplicate by resident + requested municipality/area; update the last-request timestamp on repeat attempts.
5. Ask separately for opt-in to (a) launch notification and (b) progress updates. Store both choices and consent timestamp; allow withdrawal.
6. Explain that waitlist registration does not subscribe them to operational water-point alerts.
7. When an area is launch-ready, notify only residents who opted in and prevent duplicate invitations.

## Demand reporting
Aggregate unique residents by municipality and then town/community when known. Show unique waitlisted residents, total requests, launch opt-ins, progress opt-ins, first/latest request dates, and confirmed/unresolved geography counts. Prioritise expansion using unique demand and geographic clustering, not repeated messages.

## Matching, privacy and messaging
Local fuzzy matching is primary. AI is fallback-only and may rank existing approved candidates; it cannot invent geography. Record consent purpose and timestamp. Do not send progress or launch messages without the relevant opt-in. Public reports show aggregate demand only, never waitlist contact details.
