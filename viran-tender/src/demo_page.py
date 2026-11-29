"""One-page demo (senior review 10): out/demo.html, five panels in the order of DEMO.md's 4-minute cut.

Every number is read from evidence/ (or the ledger / sealed files in out/); nothing typed by hand. Each panel: one sentence,
the numbers with their base, one real case with both dates and both official links, the rule in one line.
One HTML file: CSS and JS are read from design/site.css and design/site.js and inlined; fonts come from Google Fonts with system fallbacks, so the page still reads offline.
Run: python src/demo_page.py   (also in run.py, after report)
"""
import base64, hashlib, html, json, re
import pandas as pd
from common import EVID, ROOT

J = lambda f: json.loads((EVID / f).read_text(encoding="utf-8"))
pct = lambda x: f"{round(100 * x)}%"
e = html.escape
a = lambda url, text: f'<a href="{e(url)}" target="_blank">{e(text)}</a>'
OUT = ROOT / "out"

p1, p2, p4, p5, p6, lg = J("p1_plan_summary.json"), J("p2_plan_forward.json"), J("p4_cup_forward.json"), J("p5_id_shapes.json"), J("p6_kimdis_req.json"), J("ledger_replay.json")
lw = pd.read_csv(EVID / "p1_plan_cases.csv").set_index("tender").loc["2026/BZP 00377138/01"]
cz = pd.read_csv(EVID / "p4_cup_cases.csv").set_index("CODICE_CUP").loc["H64D23002450006"]
vp = p4["value_by_procedure"]
d = lambda s: f"{pd.Timestamp(s).day} {pd.Timestamp(s):%b %Y}"
sh = pd.read_csv(EVID / "p5_id_shapes.csv")
known = sh[sh.registry != "unknown"].sort_values("buyers", ascending=False)
el = sh[(sh.country == "EL") & (sh["shape"] == "99AAA999999999")]
L = lg["by_date"]["2026-09-01"]; la, lb = L["A_plan_lines"], L["B_windows"]
led = (OUT / "ledger_2026-09-01_scored.md").read_text(encoding="utf-8")
rows = lambda sec: [r.strip("|").split(" | ") for r in sec.splitlines() if r.startswith("| yes |")]
D0 = pd.Timestamp("2026-09-01")
hitA = sorted(rows(led.split("## B.")[0]), key=lambda r: r[4])[-2:]  # senior review 11: the latest hits, not the first rows (a forecast on 1 Sep that came 2 Sep proves little)
hitB = sorted(rows(led.split("## B.")[1]), key=lambda r: r[5])[-2:]
p2l = pd.read_csv(EVID / "p2_plan_lines.csv"); p2l["line_id"] = p2l.line_id.astype(str)
opn = pd.read_csv(EVID / "p2_open_plan_lines.csv"); opn = opn[opn.tendered != True].sort_values("value_pln", ascending=False).head(2)  # noqa: E712
# English gloss of the subjects shown (our translation, typed by hand; the original stays next to it)
GLOSS = {"Usługa prania wraz z dzierżawą": "hospital laundry with linen rental", "Sukcesywna dostawa żywności": "food supplies for 2027",
         "Delaftale 1, små personbiler": "lot 1, small passenger cars", "FKZ Los 6 Wärmetauscher": "lot 6, heat exchangers",
         "Zamówienie publiczne na świadczenia specjalistycznych usług opiekuńczych": "specialist home care for people with mental disorders",
         "Zakup i dostawa artykułów żywnościowych": "purchase and delivery of food",
         "przedaż wraz z dostarczeniem artykułów spożywczych": "sale and delivery of groceries"}
gl = lambda t: next((f' (&ldquo;{e(v)}&rdquo;, our translation)' for k, v in GLOSS.items() if str(t).startswith(k)), "")
dd = lambda a, b: (pd.Timestamp(b) - pd.Timestamp(a)).days
def bar(xl, x, yl, y):  # one ruler, 0-250 days, for every case; --f is the share of the ruler the gap covers
    n = dd(x, y)
    return (f'<div class="lead" style="--f:{min(n / 250, 1):.3f}"><div class="from"><span>{e(xl)}</span><b class="stamp">{d(x)}</b></div>'
            f'<div class="run"><div class="row"><i class="gap"><em>{n} days</em></i><div class="to"><span>{e(yl)}</span><b class="stamp">{d(y)}</b></div></div>'
            '<div class="scale" aria-hidden="true"><i>0</i><i>50</i><i>100</i><i>150</i><i>200</i><b>250<u> days</u></b></div></div></div>')
def plan_of(buyer, line):
    r = p2l[(p2l.buyer == buyer) & (p2l.line_id == line)]
    return (r.plan_date.iloc[0], r.planned_q.iloc[0] if len(r) and isinstance(r.planned_q.iloc[0], str) else None) if len(r) else (None, None)
seal = OUT / "predictions_2026-11-28.md"
sha = hashlib.sha256(seal.read_bytes()).hexdigest()
nA = re.search(r"## A\.[^\n]*\((\d+)\)", seal.read_text(encoding="utf-8"))
nB = re.search(r"## B\.[^\n]*\((\d+)\)", seal.read_text(encoding="utf-8"))

panels = [
    ("1. The tender names its parent (Poland)",
     f"{pct(p1['share_in_plan'])} of {p1['notices_read']:,} Polish national calls cite a line of the buyer's public procurement plan, public a median {p1['median_lead_days']:.0f} days before the call. "
     f"Read forward, {pct(p2['share_tendered'])} of {p2['lines']} plan lines became a call.",
     f"<p>{e(lw.buyer)} planned a PLN {lw.planned_value_pln:,.0f} civil-defence generator (plan line {e(str(lw.plan_line).split()[0])}) on <b>{d(lw.plan_date)}</b>: {a(lw.plan_url, 'plan PDF')}. "
     f"The tender came on <b>{d(lw.tender_date)}</b>, {lw.lead_days:.0f} days later: {a(lw.tender_url, 'tender ' + lw.name)}.</p>"
     + bar("plan line public", lw.plan_date, "tender published", lw.tender_date),
     "Rule: a plan line with no call yet is a tender to prepare for. Watch: the buyer's plan on ezamowienia.gov.pl."),
    ("2. The tender that never drops (Italy)",
     f"Of {p4['purchase_cups']:,} Italian purchase projects, {pct(p4['purchase_tendered_share'])} got a contract within 12 months, but {pct(vp['direct award']['cig_share'])} of the {vp['cigs']:,} contracts were direct awards "
     f"and only {100 * p4['purchase_open_call_share']:.1f}% of the projects led to an open call. The project code was on OpenCUP's public list a median {p4['purchase_median_days_from_public_list']:.0f} days before the contract.",
     f"<p>Project code H64D23002450006 (project cost EUR {float(cz.COSTO_PROGETTO):,.0f}, {e(str(cz.DESCRIZIONE_NATURA).lower())}) generated <b>{d(cz.gen)}</b>: {a(cz.opencup_url, 'OpenCUP')}. "
     f"First contract {e(cz.cig)} on <b>{d(cz.pub)}</b>, {cz.lead_days:.0f} days later, procedure &ldquo;{e(str(cz.tipo_scelta_contraente).lower())}&rdquo; (direct award) in ANAC's open data.</p>" + bar("project code generated", cz.gen, "first contract", cz.pub),
     "Rule: for most of these contracts there is no tender to wait for; the project code is the warning. Get known to the buyer before the direct award."),
    ("3. Found by itself, then checked",
     f"An ID-shape miner read the documents of {p5['tenders_with_documents']:,} tenders and ranked the ID formats they print by how many buyers print them. "
     f"Without being told, it put the registries we had found by hand at or near the top of their country, and surfaced new ones. Greek KIMDIS requests, checked in KIMDIS's own open data: "
     f"{p6['found_in_kimdis']} of {p6['tenders_citing_req']} found, public before the tender in {pct(p6['uploaded_before_tender'])} (median {p6['median_days_uploaded_before_if_before']:.0f} days).",
     '<table><tr><th>Country and registry</th><th>Rank in its country</th><th>Buyers printing it</th></tr>'
     + "".join(f"<tr><td>{e(r.country)} {e(r.registry)}</td><td>{p5['known_rank_in_country'][f'{r.country} {r.registry}']} of {(sh.country == r.country).sum()}</td><td>{r.buyers}</td></tr>" for r in known.itertuples())
     + (f"<tr><td>EL KIMDIS request (new), e.g. {e(el.examples.iloc[0].split()[0])}</td><td><b class='stamp'>new</b></td><td>{int(el.buyers.iloc[0])}</td></tr>" if len(el) else "") + "</table>",
     "Rule: an ID printed by many buyers is a registry; check it in its own site before trusting it."),
    ("4. Did it work last time?",
     f"The same rules run as of 1 Sep 2026, on data visible then: {la['came_true']} of {la['forecasts']} open plan lines ({pct(la['share'])}) and {lb['came_true']} of {lb['forecasts']} open re-tender windows ({pct(lb['share'])}) "
     f"got their call by 28 Nov 2026, against {pct(lb['placebo_share'])} placebo for the windows.",
     "".join(f"<article class=\"rec\"><p>{e(r[1])}: {e(r[3])}{gl(r[3])}. {a(r[5], 'Plan')} of {d(plan_of(r[1], r[2])[0])}" + (f", planned {plan_of(r[1], r[2])[1][-2:]}" if plan_of(r[1], r[2])[1] else ", quarter not stated")
             + f"; {a(r[6], 'call')} on {d(r[4])}, <b>{dd(D0, r[4])} days after the forecast date</b>.</p>" + bar("forecast made", D0, "call published", r[4]) + "</article>" for r in hitA)
     + "".join(f"<article class=\"rec\"><p>{e(r[1])} ({e(r[2])}): {e(r[3])}{gl(r[3])}. Window opened {d(r[4])}; {a(r[7], 'call')} on {d(r[5])}, <b>{dd(D0, r[5])} days after the forecast date</b>.</p>" + bar("forecast made", D0, "call published", r[5]) + "</article>" for r in hitB),
     "Every forecast scored with URLs: <code>out/ledger_2026-09-01_scored.md</code> (<code>src/ledger.py</code>)."),
    ("5. Check us in three months",
     f"Sealed on 28 Nov 2026: {nA.group(1) if nA else '?'} Polish plan lines and {nB.group(1) if nB else '?'} open re-tender windows with no call yet, each with the rate that applies.",
     "".join(f"<p class=\"rec\"><b>This tender does not exist yet.</b> {e(x.buyer)}: {e(str(x.subject)[:110])}{gl(x.subject)}, PLN {x.value_pln:,.0f}, "
             f"{a(x.plan_url, 'plan')} of {d(x.plan_date)}, planned {x.planned_q[-2:]}, no call on 28 Nov 2026.</p>" for x in opn.itertuples())
     + f'<dl class="seal"><dt>File</dt><dd><code>out/predictions_2026-11-28.md</code></dd><dt>sha256</dt><dd><code>{sha}</code></dd><dt>Settles</dt><dd>Part A settles 31 Mar 2027; part B window by window.</dd></dl>',
     "Score it on any later day: <code>python viran-tender/src/score_sealed.py</code>"),
]
# one key figure per panel, read from the same evidence values as the claim next to it (no new number)
FIG = [[(pct(p1['share_in_plan']), "of Polish national calls name their plan line"), (f"{p1['median_lead_days']:.0f} days", "median head start")],
       [(pct(vp['direct award']['cig_share']), "of the contracts were direct awards"), (f"{p4['purchase_median_days_from_public_list']:.0f} days", "median head start")],
       [(pct(p6['uploaded_before_tender']), "of Greek KIMDIS requests public before the tender")],
       [(pct(la['share']), "of open plan lines came true"), (pct(lb['share']), "of open re-tender windows came true"), (pct(lb['placebo_share']), "placebo for the windows")],
       [(f"{nA.group(1) if nA else '?'} + {nB.group(1) if nB else '?'}", "sealed forecasts, no call yet")]]
NAV = ["Poland: plan lines", "Italy: project codes", "The miner", "Track record", "Sealed forecast"]
# vdesign: the registry-file design (design/DIRECTION.md). Same content; every number still comes from the values above.
HEAD = [("p2", p4["purchase_median_days_from_public_list"], "Italy", "project code on OpenCUP's public list, before the contract"),
        ("p1", p1["median_lead_days"], "Poland", "line in the buyer's public procurement plan, before the call"),
        ("p3", p6["median_days_uploaded_before_if_before"], "Greece", f"KIMDIS request, when public before the tender ({pct(p6['uploaded_before_tender'])})")]
heads = "".join(f'<a class="hs" href="#{i}" style="--f:{v / 250:.3f}"><span class="hl"><b>{v:.0f}<small> days</small></b><span><strong>{c}</strong> {e(t)}</span></span><span class="ht"><i></i></span></a>' for i, v, c, t in HEAD)
figs = lambda fg: "".join(f'<div><dt>{f.replace(" days", "<small> days</small>")}</dt><dd>{fl}</dd></div>' for f, fl in fg)
# the two working tools (panel 4 replay, panel 5 watchlist): every forecast row of the ledger and of the sealed file, read from those files
cells = lambda t: [[c.strip() for c in r.strip()[1:-1].split(" | ")] for r in t.splitlines() if r.startswith("| ") and not r.startswith(("| buyer", "| came true"))]
sealt = seal.read_text(encoding="utf-8"); sA, sB = sealt.split("## B.")
byA = pd.Timestamp(re.search(r"by (\d+ \w+ \d{4})", sA).group(1)).strftime("%Y-%m-%d")
W = [dict(t="p", b=r[0], l=r[1], s=r[2], c="PL", q=r[3], v=r[4], by=byA, u=r[5]) for r in cells(sA)] + [dict(t="w", b=r[0], c=r[1], s=r[2], e=r[3], o=r[4], by=r[5], u=r[6]) for r in cells(sB)]
R = [dict(t="p", b=r[1], l=r[2], s=r[3], c="PL", d=r[4], u=r[5], k=r[6]) for r in cells(led.split("## B.")[0])] + [dict(t="w", b=r[1], c=r[2], s=r[3], o=r[4], d=r[5], u=r[6], k=r[7]) for r in cells(led.split("## B.")[1])]
cnt = lambda X, t, hit=False: sum(1 for x in X if x["t"] == t and (not hit or x["d"]))
assert (cnt(W, "p"), cnt(W, "w")) == (int(nA.group(1)), int(nB.group(1))), "sealed file rows do not match its headings"
assert (cnt(R, "p"), cnt(R, "p", True), cnt(R, "w"), cnt(R, "w", True)) == (la["forecasts"], la["came_true"], lb["forecasts"], lb["came_true"]), "ledger rows do not match evidence/ledger_replay.json"
DATA = json.dumps(dict(w=W, r=R, m=dict(d0="2026-09-01", d1="2026-11-28", pa=pct(la["share"]), pb=pct(lb["share"]), pl=pct(lb["placebo_share"]), fa=la["forecasts"], fb=lb["forecasts"])), ensure_ascii=False, separators=(",", ":")).replace("</", "<\/")
b64 = lambda f: base64.b64encode(f.read_bytes()).decode()
ics = OUT / "watchlist_2026-11-28.ics"
TOOL = {3: '<div class="desk" id="replay"><h3>Run it yourself</h3><p class="how">Drag the date from 1 Sep to 28 Nov 2026, or press Play. Each forecast made on 1 Sep is stamped on the day its call was published. Click a row for its links.</p><div class="mount"></div>'
           '<noscript><p>This tool needs JavaScript. The same rows are in <code>out/ledger_2026-09-01_scored.md</code>.</p></noscript></div>',
        4: '<div class="desk" id="watch"><h3>The whole sealed watchlist</h3><p class="how">Every sealed forecast, soonest deadline first. Filter by kind, country or word; click a row for the record and its link.</p><div class="mount"></div>'
           f'<p class="dl"><a class="btn" download="{ics.name}" href="data:text/calendar;base64,{b64(ics) if ics.exists() else ""}">Download the calendar (.ics)</a>'
           f'<a class="btn" download="{seal.name}" href="data:text/markdown;base64,{b64(seal)}">Download the sealed file</a><span>The sealed file downloads byte for byte: its sha256 is the one above.</span></p>'
           '<noscript><p>This tool needs JavaScript. The same rows are in <code>out/predictions_2026-11-28.md</code>.</p></noscript></div>'}
wrap = lambda k: k if "<article" in k or 'class="rec"' in k or k.startswith("<table") else f'<article class="rec">{k}</article>'
body = "".join(f'<section id="p{i + 1}"><div class="say"><h2>{e(re.sub(r"^[0-9][.] ", "", t))}</h2><p class="claim">{c}</p></div><dl class="find">{figs(fg)}</dl>'
               f'<div class="case">{wrap(k)}</div>{TOOL.get(i, "")}<p class="rule">{re.sub(r"^Rule: (.)", lambda m: "<b>Rule</b>" + m.group(1).upper(), r)}</p></section>' for i, ((t, c, k, r), fg) in enumerate(zip(panels, FIG)))
CSS = (ROOT / "design" / "site.css").read_text(encoding="utf-8") + (ROOT / "design" / "tools.css").read_text(encoding="utf-8")
JS = (ROOT / "design" / "site.js").read_text(encoding="utf-8") + (ROOT / "design" / "tools.js").read_text(encoding="utf-8")
page = f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tender Genealogy: demo</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&family=IBM+Plex+Mono:wght@400;500;600&family=Public+Sans:wght@400..700&display=swap">
<style>{CSS}</style>
<nav class="top" aria-label="Panels"><strong>Tender Genealogy</strong>{"".join(f'<a href="#p{i + 1}"><b>{i + 1}</b>{e(n)}</a>' for i, n in enumerate(NAV))}</nav>
<header><div class="title"><h1>Tender <i>Genealogy</i></h1><p>A tender often tells you where it came from: we learn which public events come before a purchase and watch for them before the next tender appears.</p></div>
<p class="go"><a class="btn" href="#replay">Replay the 1 Sep forecast</a><a class="btn" href="#watch">Open the sealed watchlist</a></p>
<div class="heads"><p class="cap"><span>How long the earlier record was public before the purchase (median)</span><b>day 0: the call or the contract</b></p>{heads}
<div class="axis" aria-hidden="true"><div><i>250 days before</i><i>200</i><i>150</i><i>100</i><i>50</i><i>0</i></div></div></div></header>
<main>{body}</main>
<footer><h2>What a supplier does with it</h2><dl class="acts">
<div><dt>Plan line, no call yet</dt><dd>prepare the bid and ask the buyer for a market consultation.</dd></div>
<div><dt>Project code, no tender</dt><dd>get known to the buyer before the direct award.</dd></div>
<div><dt>Failed tender</dt><dd>have the offer ready for the relaunch.</dd></div>
<div><dt>Expiring contract</dt><dd>a list of buyers likely to buy this class again.</dd></div></dl>
<p>Every sealed forecast as a calendar to import: <code>out/watchlist_2026-11-28.ics</code> (src/watch_ics.py).</p>
<p class="colophon">Viran challenge, PromptHack 05. Every number traced to a dated public source. Keys 1 to 5 jump to a panel.</p></footer>
<script type="application/json" id="data">{DATA}</script><script>{JS}</script></html>"""
page = re.sub(r"<code>(.*?)</code>", lambda m: "<code>" + re.sub(r"([/_])", r"\1<wbr>", m.group(1)) + "</code>", page)  # paths wrap after / or _, not mid-word (a hash still wraps anywhere)
(OUT / "demo.html").write_text(page, encoding="utf-8")
print("demo page ->", OUT / "demo.html")
