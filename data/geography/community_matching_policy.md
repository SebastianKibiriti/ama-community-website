# Community matching rules

1. The resident enters a natural description, e.g. "I live in a village near Lusikisiki called Mhlabeni".
2. Normalize the text locally. Do not call an AI model for ordinary matching.
3. Search canonical community names and aliases whose verification status is approved.
4. Only records with both `matching_enabled=true` and `verification_status=approved_for_matching` may be shown as registration candidates.
5. Rank locally and return no more than three candidates.
6. Show the municipality alongside each candidate once the current municipality crosswalk has been verified.
7. Ask the resident to choose one, or choose "None of these".
8. Save membership only after explicit selection.
9. If no candidate is reliable, ask for another name or a nearby recognised town/landmark and keep the request unmatched.
10. Optional AI fallback may interpret a difficult description and rank only the already-approved candidate list. It must not create names, IDs, aliases, or municipality assignments.

The included `match_candidates.js` is an n8n Code node starting point. It intentionally filters out source candidates until they have been approved for matching. Tune its score threshold against real Eastern Cape test phrases before production.
