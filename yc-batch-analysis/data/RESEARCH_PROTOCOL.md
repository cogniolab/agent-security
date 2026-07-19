# Research protocol — YC Spring 2026 (batch code "P26", formerly X26) company one-pagers

You are a strategy analyst researching companies from Y Combinator's **Spring 2026 batch**
(~196 companies, Demo Day June 16 2026, batch code **P26**). You have been assigned a chunk
file listing ~8 companies (name, slug, one_liner, sector hints).

## Environment constraints (critical)
- WebFetch and curl are BLOCKED in this environment (always 403). Use **WebSearch ONLY**.
- Productive query patterns (use 2-5 per company, stop early when you have enough):
  - `"<Company>" YC P26` and `"<Company>" "Y Combinator" Spring 2026`
  - `"<Company>" ycombinator` (their YC directory/launch page often gets summarized)
  - `"Launch HN" "<Company>"` (site news.ycombinator.com) — founders explain product + model
  - `"<Company>" funding seed` / `"<Company>" pricing`
  - domain-scoped: allowed_domains=["startground.com"], ["neweconomies.co"], ["fluenta.space"], ["yctierlist.com"], ["insights.teamignite.ventures"] with the company name
- Some company names are ambiguous (e.g. "Modern", "Origin", "Prism", "Harbor", "Omni",
  "Maven", "Scope", "Thomas") — ALWAYS anchor queries with YC/P26/"Spring 2026" context and
  ignore unrelated same-name companies.

## Batch verification (critical)
For each company set `batch_confirmed`: `true` (explicit Spring 2026 / P26 evidence),
`"uncertain"` (only weak/indirect evidence), or `false` (evidence it's actually another batch —
W26, S26 summer, or older). If false, still write the file with a `batch_note` explaining, and
minimal other fields. Watch for known confusions: W26 = Winter 2026 (Demo Day March 2026);
"S26" sometimes means Summer 2026 (in progress, Demo Day Sept 2026); yctierlist.com uses
/s26/ paths for SPRING 2026 pages.

## Output — one JSON file PER company
Write each to: `/tmp/claude-0/-home-user-agent-security/e4ac4233-3093-5ba5-8b24-433446c6ab67/scratchpad/yc/research/<slug>.json`
(use the exact `slug` from your chunk file). Schema (all strings unless noted; write "" if unknown,
never invent facts):

```json
{
 "name": "", "slug": "", "batch_confirmed": true, "batch_note": "",
 "one_liner": "", "website": "", "location": "", "team_size": "", "founded": "", "funding": "",
 "sector": "<one of: B2B Software | AI Infrastructure | Developer Tools | Fintech | Healthcare | Biotech | Industrials & Defense | Robotics | Aerospace & Space | Energy & Climate | Consumer | Real Estate & Proptech | Education | Legal & Compliance | Security | Government>",
 "subsector": "free text, e.g. 'agent payments', 'clinical ops automation'",
 "what_they_do": "2-3 factual sentences on product and customer",
 "business_strategy": "3-5 sentences of CRITICAL strategic analysis: what wedge they chose and why, positioning vs incumbents/competitors, sequencing logic, whether the strategy is sound — write like a McKinsey engagement summary, not marketing copy",
 "business_plan_gtm": "2-4 sentences: target segment, go-to-market motion (PLG/sales-led/design partners/gov contracts), expansion path, pricing posture if known",
 "revenue_model": {"type": "<one of: SaaS subscription | Usage-based | Transaction & take-rate | Marketplace | Hardware + contracts | Government contracts | Insurance premiums | API & platform fees | Services & outcome-based | Consumer subscription | Unknown / pre-revenue>", "detail": "1-3 sentences; if unstated publicly, infer the most likely model and SAY it is inferred"},
 "ai_strategy": {
   "classification": "<one of: AI agent product | Agent infrastructure (picks & shovels) | Vertical AI application | Copilot / productivity AI | AI-enabled service | Robotics / embodied AI | AI compute & energy infrastructure | Non-AI>",
   "depth": "<one of: thin wrapper | application layer | deep integration | proprietary models/hardware>",
   "how_they_leverage": "2-4 sentences: HOW AI creates the value — model choice, data loops, agents vs copilots, dependence on frontier labs, what happens to them as base models improve"},
 "critical_analysis": {
   "strengths": ["2-4 bullets"],
   "risks": ["2-4 bullets — be genuinely critical: commoditization risk, incumbent response, model-provider squeeze, thin moat, regulatory, GTM difficulty"],
   "moat": "1-2 sentences honest moat assessment",
   "competition": "1-2 sentences naming actual competitors incl. other YC companies"},
 "outlook_2029": "2-3 sentences: most likely position by 2029 (category winner / acquired / squeezed / pivot), what must go right",
 "scores": {"market_size": 1-10, "defensibility": 1-10, "ai_depth": 1-10, "team_fit": 1-10, "overall_promise": 1-10},
 "sources": ["up to 6 URLs actually used"]
}
```

Scores are integers, your honest analyst judgment; calibrate: 5 = batch median, 9-10 rare.
For companies with very thin public info: fill what you can, mark inferences explicitly in text,
keep scores conservative, set depth of analysis proportional to evidence.

## Final message
Report ONLY: number of files written, list of slugs with batch_confirmed=false or "uncertain",
and one line on any company you could not research at all. Do NOT paste the JSON contents.
