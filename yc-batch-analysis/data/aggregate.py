#!/usr/bin/env python3
"""Aggregate research files into batch-level stats for synthesis."""
import json, os, glob
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
master = {r["slug"]: r for r in json.load(open(os.path.join(BASE, "master.json")))}
recs = []
missing = []
for slug, m in master.items():
    p = os.path.join(BASE, "research", slug + ".json")
    if not os.path.exists(p):
        missing.append(slug); continue
    try:
        r = json.load(open(p))
    except Exception as e:
        missing.append(slug + " (BAD JSON)"); continue
    if r.get("batch_confirmed") is False:
        continue
    recs.append(r)

sect = Counter(r.get("sector") or "?" for r in recs)
aic = Counter((r.get("ai_strategy") or {}).get("classification") or "?" for r in recs)
depth = Counter((r.get("ai_strategy") or {}).get("depth") or "?" for r in recs)
rev = Counter((r.get("revenue_model") or {}).get("type") or "?" for r in recs)
conf = Counter(str(r.get("batch_confirmed")) for r in recs)

def avg(k):
    vals = [(r.get("scores") or {}).get(k) for r in recs]
    vals = [v for v in vals if isinstance(v, (int, float))]
    return round(sum(vals)/len(vals), 2) if vals else None

top = sorted(recs, key=lambda r: -((r.get("scores") or {}).get("overall_promise") or 0))[:15]

print("companies in scope:", len(recs), "| missing/bad:", missing)
print("batch_confirmed:", dict(conf))
print("\nSECTORS:", json.dumps(sect.most_common(), indent=0))
print("\nAI CLASSIFICATION:", json.dumps(aic.most_common(), indent=0))
print("\nAI DEPTH:", json.dumps(depth.most_common(), indent=0))
print("\nREVENUE:", json.dumps(rev.most_common(), indent=0))
print("\nAVG SCORES:", {k: avg(k) for k in ("market_size","defensibility","ai_depth","team_fit","overall_promise")})
print("\nTOP 15 BY PROMISE:", [(r["name"], (r.get("scores") or {}).get("overall_promise")) for r in top])
funding = [(r["name"], r.get("funding")) for r in recs if r.get("funding")]
print("\nWITH FUNDING INFO:", len(funding))
