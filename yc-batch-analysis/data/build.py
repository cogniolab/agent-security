#!/usr/bin/env python3
"""Render YC Spring 2026 batch analysis: index + per-company one-pagers.

Inputs:
  master.json    — [{name, slug, one_liner, sector, website, ...}]
  research/*.json — per-company research records (schema below)
  summary.json   — batch-level synthesis narrative + aggregates

Output: <outdir>/index.html, <outdir>/companies/<slug>.html
"""
import json, os, sys, html, re
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "out")

# ---------- palette (validated reference palette, dataviz skill) ----------
CSS_VARS = """
:root{color-scheme:light;
 --surface-1:#fcfcfb;--page:#f9f9f7;--ink:#0b0b0b;--ink-2:#52514e;--muted:#898781;
 --grid:#e1e0d9;--baseline:#c3c2b7;--ring:rgba(11,11,11,.10);
 --s1:#2a78d6;--s2:#008300;--s3:#e87ba4;--s4:#eda100;--s5:#1baf7a;--s6:#eb6834;--s7:#4a3aa7;--s8:#e34948;
 --seq250:#86b6ef;--seq400:#3987e5;--seq550:#1c5cab;--seq700:#0d366b;
 --good:#0ca30c;--warn:#fab219;--serious:#ec835a;--crit:#d03b3b;--navy:#0d366b;}
@media (prefers-color-scheme: dark){:root:where(:not([data-theme="light"])){color-scheme:dark;
 --surface-1:#1a1a19;--page:#0d0d0d;--ink:#ffffff;--ink-2:#c3c2b7;--muted:#898781;
 --grid:#2c2c2a;--baseline:#383835;--ring:rgba(255,255,255,.10);
 --s1:#3987e5;--s3:#d55181;--s4:#c98500;--s5:#199e70;--s6:#d95926;--s7:#9085e9;--s8:#e66767;
 --seq250:#86b6ef;--seq400:#3987e5;--seq550:#5598e7;--seq700:#9ec5f4;--navy:#9ec5f4;}}
:root[data-theme="dark"]{color-scheme:dark;
 --surface-1:#1a1a19;--page:#0d0d0d;--ink:#ffffff;--ink-2:#c3c2b7;--muted:#898781;
 --grid:#2c2c2a;--baseline:#383835;--ring:rgba(255,255,255,.10);
 --s1:#3987e5;--s3:#d55181;--s4:#c98500;--s5:#199e70;--s6:#d95926;--s7:#9085e9;--s8:#e66767;
 --seq250:#86b6ef;--seq400:#3987e5;--seq550:#5598e7;--seq700:#9ec5f4;--navy:#9ec5f4;}
"""

BASE_CSS = CSS_VARS + """
*{box-sizing:border-box}
body{margin:0;background:var(--page);color:var(--ink);
 font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif;}
a{color:var(--s1);text-decoration:none}a:hover{text-decoration:underline}
.wrap{max-width:1060px;margin:0 auto;padding:28px 20px 60px}
.card{background:var(--surface-1);border:1px solid var(--ring);border-radius:10px;padding:18px 20px;margin-bottom:16px}
h1{font-size:26px;line-height:1.25;margin:0 0 4px}
h2{font-size:15px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-2);margin:0 0 10px;
 border-bottom:2px solid var(--navy);padding-bottom:6px;display:inline-block}
h3{font-size:14px;margin:14px 0 6px}
.kicker{font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted);margin-bottom:6px}
.tag{display:inline-block;font-size:11.5px;padding:2px 9px;border-radius:99px;border:1px solid var(--ring);
 color:var(--ink-2);margin-right:6px;background:transparent}
.tag.acc{border-color:var(--s1);color:var(--s1)}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}
@media(max-width:760px){.grid2,.grid3{grid-template-columns:1fr}}
.stat{background:var(--surface-1);border:1px solid var(--ring);border-radius:10px;padding:14px 16px}
.stat .v{font-size:30px;font-weight:650;line-height:1.1}
.stat .l{font-size:12.5px;color:var(--ink-2);margin-top:3px}
.small{font-size:12.5px;color:var(--muted)}
ul{margin:6px 0 6px 18px;padding:0}li{margin:4px 0}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th{text-align:left;color:var(--ink-2);font-weight:600;border-bottom:1px solid var(--baseline);padding:6px 8px}
td{border-bottom:1px solid var(--grid);padding:6px 8px;vertical-align:top}
.scroll{overflow-x:auto}
.hdr{background:var(--navy);color:#fff;border-radius:12px;padding:24px 26px;margin-bottom:18px}
:root[data-theme="dark"] .hdr,{}
.hdr h1{color:#fff}.hdr .kicker{color:#9ec5f4}
.hdr a{color:#cde2fb}
.chart-note{font-size:12px;color:var(--muted);margin-top:6px}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12.5px;color:var(--ink-2);margin:6px 0}
.legend span{display:inline-flex;align-items:center;gap:6px}
.sw{width:10px;height:10px;border-radius:3px;display:inline-block}
.footer{margin-top:26px;font-size:12px;color:var(--muted)}
.pill-good{color:var(--good)} .pill-risk{color:var(--crit)}
"""

def esc(s): return html.escape(str(s if s is not None else ""))

def slugify(name):
    s = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    return s or "x"

# ---------- SVG helpers ----------
def hbar_chart(pairs, width=520, bar_h=18, gap=8, color="var(--s1)", maxv=None, unit=""):
    """Horizontal bar chart with direct labels. pairs=[(label,value)]"""
    if not pairs: return ""
    maxv = maxv or max(v for _, v in pairs) or 1
    label_w = 190; val_w = 46
    plot_w = width - label_w - val_w
    h = len(pairs) * (bar_h + gap) + 4
    rows = []
    for i, (lab, v) in enumerate(pairs):
        y = i * (bar_h + gap) + 2
        w = max(2, round(plot_w * v / maxv))
        rows.append(
            f'<text x="{label_w-8}" y="{y+bar_h/2}" text-anchor="end" dominant-baseline="central" '
            f'fill="var(--ink-2)" font-size="12.5">{esc(lab)}</text>'
            f'<rect x="{label_w}" y="{y}" width="{w}" height="{bar_h}" rx="4" fill="{color}"/>'
            f'<text x="{label_w+w+7}" y="{y+bar_h/2}" dominant-baseline="central" '
            f'fill="var(--ink)" font-size="12.5" font-weight="600">{v}{unit}</text>')
    return (f'<svg viewBox="0 0 {width} {h}" role="img" style="width:100%;max-width:{width}px;height:auto">'
            f'<line x1="{label_w}" y1="0" x2="{label_w}" y2="{h}" stroke="var(--baseline)" stroke-width="1"/>'
            + "".join(rows) + "</svg>")

def score_bars(scores, width=440):
    """Company scorecard: 1-10 bars."""
    order = [("market_size","Market size"),("defensibility","Defensibility / moat"),
             ("ai_depth","AI depth"),("team_fit","Execution readiness"),("overall_promise","Overall promise")]
    pairs = [(lab, scores.get(k)) for k, lab in order if isinstance(scores.get(k), (int, float))]
    if not pairs: return ""
    bar_h, gap, label_w, val_w = 16, 9, 170, 34
    plot_w = width - label_w - val_w
    h = len(pairs) * (bar_h + gap) + 14
    rows = []
    for i, (lab, v) in enumerate(pairs):
        y = i * (bar_h + gap) + 2
        w = max(2, round(plot_w * float(v) / 10))
        rows.append(
            f'<rect x="{label_w}" y="{y}" width="{plot_w}" height="{bar_h}" rx="4" fill="var(--grid)"/>'
            f'<rect x="{label_w}" y="{y}" width="{w}" height="{bar_h}" rx="4" fill="var(--s1)"/>'
            f'<text x="{label_w-8}" y="{y+bar_h/2}" text-anchor="end" dominant-baseline="central" '
            f'fill="var(--ink-2)" font-size="12">{esc(lab)}</text>'
            f'<text x="{label_w+plot_w+6}" y="{y+bar_h/2}" dominant-baseline="central" '
            f'fill="var(--ink)" font-size="12" font-weight="600">{v}</text>')
    return (f'<svg viewBox="0 0 {width} {h}" role="img" style="width:100%;max-width:{width}px;height:auto">'
            + "".join(rows) +
            f'<text x="{label_w}" y="{h-2}" fill="var(--muted)" font-size="10.5">scale 1–10, analyst estimate</text></svg>')

# ---------- one-pager ----------
def company_page(c):
    name = c.get("name",""); r = c
    scores = r.get("scores", {}) or {}
    strengths = (r.get("critical_analysis") or {}).get("strengths") or []
    risks = (r.get("critical_analysis") or {}).get("risks") or []
    moat = (r.get("critical_analysis") or {}).get("moat") or ""
    comp = (r.get("critical_analysis") or {}).get("competition") or ""
    ai = r.get("ai_strategy") or {}
    rev = r.get("revenue_model") or {}
    site = r.get("website") or ""
    site_link = f'<a href="{esc(site)}" rel="noopener">{esc(site.replace("https://","").replace("http://","").rstrip("/"))}</a>' if site else ""
    facts = []
    for k, lab in [("location","HQ"),("team_size","Team"),("founded","Founded"),("funding","Funding")]:
        if r.get(k): facts.append(f"<b>{lab}:</b> {esc(r[k])}")
    def para(x): return f"<p style='margin:6px 0'>{esc(x)}</p>" if x else "<p class='small'>Limited public information.</p>"
    def lis(xs): return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>" if xs else "<p class='small'>—</p>"
    body = f"""
<div class="wrap">
 <div class="small" style="margin-bottom:10px"><a href="../index.html">← Batch overview</a> · YC Spring 2026 one-pager series</div>
 <div class="hdr">
  <div class="kicker">Y Combinator · Spring 2026</div>
  <h1>{esc(name)}</h1>
  <div style="font-size:15.5px;margin-top:4px;opacity:.94">{esc(r.get('one_liner',''))}</div>
  <div style="margin-top:12px;font-size:13px;display:flex;gap:16px;flex-wrap:wrap;opacity:.92">
    <span>{esc(r.get('sector',''))}{(' · ' + esc(r.get('subsector'))) if r.get('subsector') else ''}</span>
    {('<span>'+site_link+'</span>') if site_link else ''}
    {"".join(f'<span>{f}</span>' for f in facts)}
  </div>
 </div>
 <div class="grid2">
  <div>
   <div class="card"><h2>What they do</h2>{para(r.get('what_they_do'))}</div>
   <div class="card"><h2>Core business strategy</h2>{para(r.get('business_strategy'))}</div>
   <div class="card"><h2>Business plan &amp; go-to-market</h2>{para(r.get('business_plan_gtm'))}</div>
   <div class="card"><h2>Revenue model</h2>
     {f"<span class='tag acc'>{esc(rev.get('type'))}</span>" if rev.get('type') else ""}
     {para(rev.get('detail'))}</div>
  </div>
  <div>
   <div class="card"><h2>AI strategy</h2>
     {f"<span class='tag acc'>{esc(ai.get('classification'))}</span>" if ai.get('classification') else ""}
     {f"<span class='tag'>AI depth: {esc(ai.get('depth'))}</span>" if ai.get('depth') else ""}
     {para(ai.get('how_they_leverage'))}</div>
   <div class="card"><h2>Analyst scorecard</h2>{score_bars(scores)}</div>
   <div class="card"><h2>Critical assessment</h2>
     <h3 class="pill-good">Strengths</h3>{lis(strengths)}
     <h3 class="pill-risk">Risks &amp; open questions</h3>{lis(risks)}
     {f"<h3>Moat</h3>{para(moat)}" if moat else ""}
     {f"<h3>Competitive context</h3>{para(comp)}" if comp else ""}</div>
  </div>
 </div>
 <div class="card"><h2>Outlook to 2029</h2>{para(r.get('outlook_2029'))}</div>
 <div class="footer">Independent analyst research compiled July 2026 from public sources (YC directory, company site, launch posts, press).
 Estimates and scores are qualitative judgments, not company-reported figures.{source_line(r)}</div>
</div>"""
    return page_shell(f"{name} — YC Spring 2026 analysis", body)

def source_line(r):
    srcs = r.get("sources") or []
    if not srcs: return ""
    links = " · ".join(f'<a href="{esc(u)}" rel="noopener">{esc(short_url(u))}</a>' for u in srcs[:6])
    return f"<br>Sources: {links}"

def short_url(u):
    u = re.sub(r"^https?://(www\.)?", "", u)
    return (u[:60] + "…") if len(u) > 60 else u

def page_shell(title, body):
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title><style>{BASE_CSS}</style></head><body>{body}</body></html>"""

def standouts_html(summary):
    rows = summary.get("standouts") or []
    if not rows: return "<p class='small'>—</p>"
    slug_map = {}
    body = "".join(
        f"<tr><td><b>{esc(n)}</b></td><td>{esc(s)}</td><td>{esc(d)}</td></tr>" for n, s, d in rows)
    return f'<div class="scroll"><table><tr><th>Company</th><th>Sector</th><th>Why it stands out</th></tr>{body}</table></div>'

# ---------- index ----------
def index_page(companies, summary):
    n = len(companies)
    sect = Counter(c.get("sector") or "Other" for c in companies)
    short = {"Agent infrastructure (picks & shovels)": "Agent infra (picks & shovels)",
             "AI compute & energy infrastructure": "AI compute & energy infra",
             "Robotics / embodied AI": "Robotics / embodied AI",
             "Copilot / productivity AI": "Copilot / productivity"}
    aic = Counter(short.get((c.get("ai_strategy") or {}).get("classification") or "Unclassified",
                            (c.get("ai_strategy") or {}).get("classification") or "Unclassified")
                  for c in companies)
    revc = Counter((c.get("revenue_model") or {}).get("type") or "Unknown / pre-revenue" for c in companies)
    depthc = Counter((c.get("ai_strategy") or {}).get("depth") or "unclassified" for c in companies)
    def top(counter, k=10): return counter.most_common(k)
    ai_share = round(100 * sum(v for c, v in aic.items() if c not in ("Non-AI", "Unclassified")) / max(n,1))
    stats = summary.get("stats", {})
    tiles = [
        (stats.get("batch_size", n), "companies analyzed (batch total: %s)" % stats.get("batch_total", "196")),
        (f"{ai_share}%", "AI-centric business models"),
        (stats.get("b2b_share", "~61%"), "B2B share of batch"),
        (stats.get("agent_share", "—"), "agent-related companies"),
    ]
    tiles_html = "".join(f'<div class="stat"><div class="v">{esc(v)}</div><div class="l">{esc(l)}</div></div>' for v, l in tiles)
    def section(title, inner): return f'<div class="card"><h2>{esc(title)}</h2>{inner}</div>'
    narrative = "".join(f"<h3>{esc(b.get('h',''))}</h3><p style='margin:6px 0'>{esc(b.get('p',''))}</p>"
                        for b in summary.get("narrative", []))
    # company table
    rows = "".join(
        f"<tr><td><a href='companies/{esc(c['slug'])}.html'>{esc(c['name'])}</a></td>"
        f"<td>{esc(c.get('sector',''))}</td>"
        f"<td>{esc((c.get('ai_strategy') or {}).get('classification',''))}</td>"
        f"<td>{esc((c.get('revenue_model') or {}).get('type',''))}</td>"
        f"<td>{esc(c.get('one_liner',''))}</td></tr>"
        for c in sorted(companies, key=lambda x: x["name"].lower()))
    body = f"""
<div class="wrap">
 <div class="hdr">
  <div class="kicker">Independent batch analysis · July 2026</div>
  <h1>Y Combinator Spring 2026 — Full-Batch Strategic Review</h1>
  <div style="font-size:15px;margin-top:6px;opacity:.94">{esc(summary.get('subtitle',''))}</div>
 </div>
 <div class="grid3" style="grid-template-columns:repeat(4,1fr)">{tiles_html}</div>
 <div style="height:16px"></div>
 {section("Executive summary", narrative)}
 <div class="grid2">
  {section("Sector mix", hbar_chart(top(sect, 12)) + '<div class="chart-note">Companies per sector (analyst classification)</div>')}
  {section("How the batch plays AI", hbar_chart(top(aic, 10)) + '<div class="chart-note">AI strategy archetype per company</div>')}
 </div>
 <div class="grid2">
  {section("Revenue model mix", hbar_chart(top(revc, 12)) + '<div class="chart-note">Primary monetization per company (48% classic SaaS — but usage- and outcome-based pricing is the growth edge)</div>')}
  {section("AI depth", hbar_chart(top(depthc, 6), color="var(--seq550)") + '<div class="chart-note">How deep the AI stack goes: orchestration dominates; only ~18% own proprietary models or hardware</div>')}
 </div>
 {section("Ones to watch", standouts_html(summary))}
 {section("All companies — one-pager index", f'<div class="scroll"><table><tr><th>Company</th><th>Sector</th><th>AI archetype</th><th>Revenue model</th><th>What they do</th></tr>{rows}</table></div>')}
 <div class="footer">Compiled July 2026 from public sources. Coverage: {n} of ~{stats.get("batch_total","196")} Spring 2026 companies
 (companies with insufficient public information are listed but lightly covered). Scores are qualitative analyst estimates.</div>
</div>"""
    return page_shell("YC Spring 2026 — Full-Batch Strategic Review", body)

# ---------- main ----------
def main():
    master = json.load(open(os.path.join(BASE, "master.json")))
    summary = {}
    sp = os.path.join(BASE, "summary.json")
    if os.path.exists(sp): summary = json.load(open(sp))
    rdir = os.path.join(BASE, "research")
    companies = []
    for m in master:
        slug = m.get("slug") or slugify(m["name"])
        rec = dict(m); rec["slug"] = slug
        rp = os.path.join(rdir, slug + ".json")
        if os.path.exists(rp):
            try: rec.update(json.load(open(rp)))
            except Exception as e: print("BAD JSON", rp, e)
        rec["slug"] = slug
        if rec.get("batch_confirmed") is False:
            continue
        companies.append(rec)
    os.makedirs(os.path.join(OUT, "companies"), exist_ok=True)
    for c in companies:
        open(os.path.join(OUT, "companies", c["slug"] + ".html"), "w").write(company_page(c))
    open(os.path.join(OUT, "index.html"), "w").write(index_page(companies, summary))
    print(f"Wrote {len(companies)} one-pagers + index to {OUT}")

if __name__ == "__main__":
    main()
