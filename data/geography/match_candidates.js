// AMA Community candidate matcher — n8n Code node helper
// Input contract:
//   $json.query: resident's free-text place description
//   $json.communities: canonical community rows
//   $json.aliases: approved alias rows
// Only approved, matching-enabled communities are eligible for automatic suggestions.
// This code ranks candidates; it never assigns a resident or creates a community.

function normalize(value) {
  return String(value || "")
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, " ")
    .trim()
    .replace(/\s+/g, " ");
}

const STOPWORDS = new Set([
  "i","live","in","a","an","the","village","community","called","near",
  "from","at","around","my","is","situated","located","by","of","to",
  "please","join","register","resident","town","area"
]);

function coreTokens(value) {
  return normalize(value).split(" ").filter(t => t && !STOPWORDS.has(t));
}

function diceCoefficient(a, b) {
  if (!a || !b) return 0;
  if (a === b) return 1;
  if (a.length < 2 || b.length < 2) return 0;
  const grams = s => {
    const out = new Map();
    for (let i = 0; i < s.length - 1; i++) {
      const g = s.slice(i, i + 2);
      out.set(g, (out.get(g) || 0) + 1);
    }
    return out;
  };
  const A = grams(a), B = grams(b);
  let overlap = 0, totalA = 0, totalB = 0;
  for (const n of A.values()) totalA += n;
  for (const n of B.values()) totalB += n;
  for (const [g, n] of A) overlap += Math.min(n, B.get(g) || 0);
  return (2 * overlap) / (totalA + totalB);
}

function scoreName(query, name) {
  const q = normalize(query);
  const n = normalize(name);
  if (!q || !n) return 0;
  if (q === n) return 1;

  const qTokens = coreTokens(query);
  const nTokens = coreTokens(name);
  if (!nTokens.length) return 0;

  const qSet = new Set(qTokens);
  const tokenCoverage = nTokens.filter(t => qSet.has(t)).length / nTokens.length;
  const phraseIncluded = q.includes(n) || n.includes(q);
  const compactIncluded = q.replace(/ /g, "").includes(n.replace(/ /g, ""));

  // A named village embedded in a natural sentence should rank strongly.
  const bestToken = Math.max(...nTokens.map(nt =>
    Math.max(0, ...qTokens.map(qt => diceCoefficient(qt, nt)))
  ), 0);
  const fuzzy = diceCoefficient(q, n);

  return Math.min(1, Math.max(
    tokenCoverage,
    phraseIncluded ? 0.96 : 0,
    compactIncluded ? 0.92 : 0,
    bestToken * 0.82,
    fuzzy * 0.9
  ));
}

const input = $input.first().json;
const query = String(input.query || input.entered_place_text || "").trim();
const communities = Array.isArray(input.communities) ? input.communities : [];
const aliases = Array.isArray(input.aliases) ? input.aliases : [];

const aliasMap = new Map();
for (const alias of aliases) {
  if (alias.verification_status !== "approved") continue;
  const id = String(alias.community_id || "");
  if (!id) continue;
  if (!aliasMap.has(id)) aliasMap.set(id, []);
  aliasMap.get(id).push(alias.alias_name || alias.normalized_alias || "");
}

const candidates = [];
for (const community of communities) {
  if (community.matching_enabled !== true) continue;
  if (community.verification_status !== "approved_for_matching") continue;
  if (!community.community_id || !community.name) continue;

  const names = [
    { value: community.name, type: "canonical" },
    ...(aliasMap.get(String(community.community_id)) || []).map(value => ({ value, type: "alias" }))
  ];
  let best = { score: 0, matched_name: "", match_type: "none" };
  for (const candidateName of names) {
    const score = scoreName(query, candidateName.value);
    if (score > best.score) {
      best = { score, matched_name: candidateName.value, match_type: candidateName.type };
    }
  }
  if (best.score >= 0.45) {
    candidates.push({
      community_id: community.community_id,
      name: community.name,
      municipality_id: community.municipality_id || "",
      municipality_name: community.municipality_name || "",
      geographic_level: community.geographic_level || "",
      score: Number(best.score.toFixed(3)),
      matched_name: best.matched_name,
      match_type: best.match_type
    });
  }
}

candidates.sort((a, b) => b.score - a.score || a.name.localeCompare(b.name));
const top = candidates.slice(0, 3);
const bestScore = top[0]?.score || 0;
const runnerUp = top[1]?.score || 0;
const ambiguous = top.length > 1 && (bestScore - runnerUp) < 0.08;

return [{
  json: {
    ...input,
    normalized_query: normalize(query),
    matching_method: top.length ? "local_fuzzy" : "none",
    candidates: top,
    candidate_count: top.length,
    requires_resident_confirmation: top.length > 0,
    ambiguous_match: ambiguous,
    no_reliable_match: top.length === 0
  }
}];
