"""Claim check: every headline number in WRITEUP.md and DEMO.md is recomputed from evidence/ and must appear in the text.

Fails (exit 1) if a doc number drifts from the evidence after a rerun. Run: python src/check_claims.py
"""
import glob, json, re, sys
import pandas as pd
from common import EVID, ROOT

J = lambda f: json.loads((EVID / f).read_text(encoding="utf-8"))
pct = lambda x: f"{round(x * 100)}%"
r1b, r1, r2, r2b, r2c, ch = (J(f + ".json") for f in ["r1b_pin_rate_ted", "r1_pin_summary", "r2_radar_summary",
                                                     "r2b_backtest", "r2c_live_check", "trigger_chains_summary"])
m14 = J("m14_failed_backtest.json")
p1 = J("p1_plan_summary.json")
p2 = J("p2_plan_forward.json")
g1 = J("g1_coverage.json")
g1p = f"{pct(g1['any'])} had a public ancestor"
p1p = f"{pct(p1['share_in_plan'])} of {p1['notices_read']:,} national calls cite"
mf, ma = m14["failed"], m14["awarded"]
m14p = f"{pct(mf['hit_tight'])} of {mf['n']} cases, vs {pct(ma['hit_tight'])} after a successful award and {pct(mf['placebo_tight'])} placebo"
t = pd.read_csv(EVID / "miner_triggers.csv")
t = t[(t.lead_days >= 30) & (t.lead_days < 3650)]  # same filter as report.py
cache = [json.load(open(f, encoding="utf-8")) for f in glob.glob(str(ROOT / "cache/llm-*.json"))]
usd = sum((c.get("usage") or {}).get("cost", 0) or 0 for c in cache if isinstance(c, dict) and isinstance(c.get("usage"), dict))
h, pl, lh, lp = (pct(x) for x in (r2b["hit_strict"], r2b["placebo_strict"], r2c["hit_share_all"], r2c["placebo_share_all"]))
small = r2b["by_buyer_activity"]["under 20 calls"]
big = r2b["by_buyer_activity"]["100+ calls (capped)"]
common = [m14p, f"{pct(r1b['share_tight_pin'])} of 300", f"{len(t)} ", f"{h} of", f"{pl} placebo", f"{lh} of the", f"{lp} placebo"]
need = {  # every phrase must appear verbatim; phrases carry context so each occurrence of a number is checked
    "WRITEUP.md": common + [f"median {mf['median_lead_days_tight']:.0f} days; counting only calls 14+ days later (no quick relaunches), {pct(mf['hit_tight_14d_plus'])} vs {pct(ma['hit_tight_14d_plus'])}. Buyers", f"of {mf['n']} procedures in 2025", f"median {int(r1['lead_days_median'])} days", f"in the Viran dataset's {r1['pairs']} PIN -> call pairs the PIN came a median {int(r1['lead_days_median'])} days", f"{r1['pairs']} dated pairs", f"{r2['radar_rows']} recurring",
                   f"open now ({r2['open_now']})", f"{r2['single_bid_rows']} of them", f"{r2b['contracts_tested']} ended",
                   f"{h} were followed", f"against {pl} when", f"{pct(r2b['hit_tight'])} vs {r2b['placebo_tight'] * 100:.1f}%",
                   f"{pct(small['hit_strict'])} vs {pct(small['placebo_strict'])}", f"{r2c['hits']} ({lh})", f"against {lp} placebo",
                   f"median of only {r2c['median_days_window_open']} days", f"{len(t)} quoted", f"(median {int(t.lead_days.median())} days)",
                   f"{len(pd.read_csv(EVID / 'rule_cards.csv'))} rule cards", p1p, f"public a median {p1['median_lead_days']:.0f} days before the call ({pct(p1['share_lead_90d_plus'])} at 90+ days; {pct(p1['share_lead_under_14d'])} under 14 days)", g1p, f"{pct(g1['pin_only'])} had a prior information notice", f"(placebo {pct(g1['placebo_any'])}), {pct(g1['any_lead_90d_plus'])} at least 90 days", f"{pct(g1['expiring'])} (placebo {pct(g1['placebo_expiring'])})", f"{pct(g1['failed'])} (placebo {pct(g1['placebo_failed'])})", f"{pct(g1['any'])} vs {pct(g1['placebo_any'])} placebo (the PIN share is in both), {pct(g1['any_lead_90d_plus'])} public 90+ days ahead, {pct(g1['any_lead_365d_plus'])} 365+ days", f"For {p1['cases']} random cases we opened the plan versions and found the line in {p1['line_found_in_plan']} of them", f"median {p1['median_lead_days']:.0f} days before the call; {pct(p1['share_lead_90d_plus'])} at 90+ days and {pct(p1['share_lead_under_14d'])} under 14 days", f"of {p2['lines']} planned purchases in {p2['plans_read']} random plans", f"{pct(p2['share_tendered'])} already have a call", f"{pct(p2['share_quarter_over_tendered'])} of the lines whose planned quarter is over; {p2['q4_open']} lines planned for Q4", f"{pct(p1['share_in_first_version'])} were already in the plan's first version, a median {p1['median_lead_days_first_version']:.0f} days ahead", f"{ch['chains']} chains, {ch['tenders_in_chains']} tenders", f"USD {usd:.2f}"], 
    "DEMO.md": common + [f"only {int(r1['lead_days_median'])} days", f"{h} of ended", f"{pct(small['hit_strict'])} vs {pct(small['placebo_strict'])}",
                         f"{h} vs {pl}", f"{lh} vs {lp}",
                         p1p, f"public a median {p1['median_lead_days']:.0f} days before the call ({pct(p1['share_lead_90d_plus'])} at 90+ days",
                         f"{pct(g1['pin_only'])} had a PIN; beyond those, the new rules add {pct(g1['added_beyond_pin'])} more, against {pct(g1['placebo_added_beyond_pin'])} placebo",
                         f"{pct(big['hit_strict'])} of the time in our backtest, against {pct(big['placebo_strict'])} placebo"],
}
# supplier brief counts (CPV 33, the demo file) are quoted in prose: read them from its section headings
sb = (ROOT / "out/supplier_33_all.md").read_text(encoding="utf-8")
g = lambda rx: re.search(rx, sb).groups()
nr, no = g(r"## 1\. Re-tenders to prepare for \((\d+) contracts, (\d+) windows open now\)")
nt, nc, nw = g(r"## 4\. Failed tenders.*?\((\d+) result notices in the last 60 days; newest (\d+) procedures checked, (\d+) not relaunched yet\)")
ns = str(len(re.findall(r"^\| [^|]+ \| \d+ \| \d+ ", sb.split("## 2.")[1].split("## 3.")[0], re.M)))
need["WRITEUP.md"] += [f"it lists {nr} recurring contracts", f"open now ({no})", f"the {ns} signal types that came before",
                       f"({nt} result notices on TED; the newest, counted once per procedure: {nc} checked live)", f"{nw} of those {nc} are not relaunched yet"]
need["DEMO.md"] += [f"{nr} CPV 33 contracts", f"{no} open now", f"{nw} of the newest {nc} not relaunched yet"]
need["WRITEUP.md"].append(f"and {int(pd.read_csv(EVID / 'r2_radar.csv').renewable.sum())} allow renewal")
need["WRITEUP.md"].append(f"(all medical products), {pct(r2b['strict_specific_class']['hit'])} vs {pct(r2b['strict_specific_class']['placebo'])} placebo")
_s5 = pd.read_csv(EVID / "p5_id_shapes.csv").set_index(["country", "shape"]).buyers  # P5 ID-shape miner
need["WRITEUP.md"] += [f"in the {J('p5_id_shapes.json')['tenders_with_documents']:,} tenders' documents", f"all {J('p5_id_shapes.json')['known_rediscovered']} registries above that mix letters and digits, come back",
                       f"(printed by {_s5[('EL', '99AAA999999999')]} buyers)", f"(PAAP, {_s5[('RO', '9999999_9999_AAAAA9999999')]} buyers)",
                       f"project numbers ({_s5[('PL', 'AAAA.99.99-AA.99-9999/99')]})", f"case numbers ({_s5[('FI', 'AA/9999/9999')]})"]
_y5 = pd.read_csv(EVID / "p5_id_shapes.csv").set_index(["country", "shape"]).id_year_before_tender_year
need["WRITEUP.md"] += [f"Finnish case numbers {pct(_y5[('FI', 'AA/9999/9999')])}"]
_k6 = J("p6_kimdis_req.json")  # P6 Greek KIMDIS requests checked in their own registry
need["WRITEUP.md"] += [f"of {_k6['found_in_kimdis']} Greek tenders whose cited KIMDIS request we found in KIMDIS's open data, {pct(_k6['uploaded_before_tender'])} had it uploaded before the tender, a median {_k6['median_days_uploaded_before_if_before']:.0f} days earlier", f"the buyer signed it before the tender in {pct(_k6['signed_before_tender'])}"]
assert min(_y5[k] for k in [("PL", "AAAA.99.99-AA.99-9999/99"), ("LV", "9.9.9.9/9/99/A/999"), ("SK", "AAA-AAAAA-999-9999-AA-AAAA")]) == 1, "WRITEUP says every EU project number predates"
_b = r2c["by_subset"]  # R2 play subsets (atenos flaw-suspicion r2-play-not-backtested-by-subset)
need["WRITEUP.md"].append(f"live so far {pct(_b['single_bid_true']['hit_share'])} of {_b['single_bid_true']['n']} against {pct(_b['single_bid_false']['hit_share'])} of {_b['single_bid_false']['n']}")
_h = r2b["by_single_bid"]  # same split on TED history, complete windows (atenos flaw-suspicion single-bid-exposure-time)
need["WRITEUP.md"].append(f"{pct(_h['true']['hit_strict'])} of {_h['true']['n']} against {pct(_h['false']['hit_strict'])} of {_h['false']['n']} others, placebo {pct(_h['true']['placebo_strict'])} and {pct(_h['false']['placebo_strict'])}")
need["WRITEUP.md"].append(f"{pct(_b['renewable_true']['hit_share'])} of {_b['renewable_true']['n']}")
need["WRITEUP.md"].append(f"({pct(r2c['specific_class_share_all'])} vs {pct(r2c['placebo_specific_class_share_all'])} without division-level classes)")
need["WRITEUP.md"].append(f"such as 3300, {pct(g1['expiring_specific_class'])} vs {pct(g1['placebo_expiring_specific_class'])}.")
need["HUB.md"] = [f"{pct(r1b['share_tight_pin'])} of 300", f"{h} were followed", f"against {pl} placebo", 
                 f"{pct(p1['share_in_plan'])} of national calls", f"public a median {p1['median_lead_days']:.0f} days before the call.", f"{len(t)} triggers", g1p, f"the new rules add {pct(g1['added_beyond_pin'])} more, against {pct(g1['placebo_added_beyond_pin'])} placebo", f"{pct(mf['hit_tight'])} relaunched within 180 days, against {pct(ma['hit_tight'])} after a successful award"]  # paste-ready hub fields
# P3 cited registry IDs (p3_cited_ids.py): Italian CUP share and OpenCUP lead, CUI and SMIS shares, the WRITEUP example row
p3 = J("p3_cited_ids.json")["by_type"]; czmin = int(p3['CZ-EU']['min_lead_years']); cup, cui, smis = p3["CUP"], p3["CUI"], p3["SMIS"]
p3p = f"{pct(cup['share_with_documents'])} of Italian tenders with documents cite a CUP project code, registered a median {cup['median_lead_days']:.0f} days before the tender"
ex = pd.read_csv(ROOT / "evidence/p3_cited_cases.csv"); ex = ex[ex.first_id == "F74D26000210007"].iloc[0]
dd = lambda s: f"{pd.Timestamp(s).day} {pd.Timestamp(s):%b %Y}"
need["WRITEUP.md"] += [f"{pct(cup['share_with_documents'])} of the {cup['tenders_with_documents']} Italian tenders with documents cite a CUP project code",
                       f"a median {cup['median_lead_days']:.0f} days before the tender ({pct(cup['share_lead_90d_plus'])} at 90+ days",
                       f"CUP registered {dd(ex.cup_date)}, tender {dd(ex.tender_date)}", f"{pct(cui['share_with_documents'])} cite a CUI line", f"{cup['median_lead_days_newest_cup']:.0f} days if a tender citing several CUPs is dated by its newest, {cup['median_lead_days_one_per_buyer']:.0f} with one value per buyer",
                       f"in Romania {pct(smis['share_with_documents'])} of tenders with documents cite", f"in Czechia {pct(p3['CZ-EU']['share_with_documents'])} cite an EU project number from a funding call at least {czmin} years earlier"]
need["WRITEUP.md"] += [p3p]  # key results bullet
lg = J("ledger_replay.json")["by_date"]["2026-09-01"]; la, lb = lg["A_plan_lines"], lg["B_windows"]  # src/ledger.py
lgp = (f"listed {la['forecasts']} open plan lines and {lb['forecasts']} open windows; {pct(la['share'])} and {pct(lb['share'])} came true by 28 Nov 2026 "
       f"(a window that closed in between counts only up to its close), against {pct(lb['placebo_share'])} placebo for the windows")
need["WRITEUP.md"] += [lgp]; need["HUB.md"] += [lgp]
_t = json.loads((EVID / "r2d_time_placebo.json").read_text(encoding="utf-8"))  # time placebo (atenos flaw-suspicion r2-placebo-class-base-rate)
for _f in ("WRITEUP.md", "HUB.md", "DEMO.md"):
    need[_f].append(f"for {_t['cases']} contracts that ran 2+ years")
    need[_f].append(f"({pct(_t['hit_real_window'])} vs {pct(_t['hit_year_earlier'])}")
for _f in ("WRITEUP.md", "DEMO.md"):
    need[_f].append(f"{pct(_t['tight_real_window'])} vs {pct(_t['tight_year_earlier'])} when the title also matches" if _f == "WRITEUP.md" else f"{pct(_t['tight_real_window'])} vs {pct(_t['tight_year_earlier'])} with matching titles")
need["DEMO.md"] += [f"{pct(la['share'])} of the open plan lines and {pct(lb['share'])} of the open windows came true by 28 Nov 2026, against {pct(lb['placebo_share'])} placebo"]
# P4 CUP forward test (src/p4_cup_forward.py; needs the Italian open-data files in cache/it, its output is in evidence/)
_p4f = EVID / "p4_cup_forward.json"
if _p4f.exists():
    _p4 = json.loads(_p4f.read_text(encoding="utf-8"))
    _p4p = (f"of {_p4['purchase_cups']:,} PNRR purchase projects registered on OpenCUP from Nov 2023 to Jan 2024, {pct(_p4['purchase_tendered_share'])} got a contract code (CIG) citing them "
            f"within the following 12 months, a median {_p4['purchase_median_lead_days']:.0f} days after registration, while {'none' if _p4['control_tendered_share'] == 0 else pct(_p4['control_tendered_share'])} of the {_p4['control_cups']:,} grant projects did (a sanity check: grants need no contract); "
            f"{pct(_p4['first_cig_procedure']['AFFIDAMENTO DIRETTO'])} of those first contracts were direct awards, so the project code was the only public signal before the money was spent, "
            f"and only {_p4['purchase_open_call_share'] * 100:.1f}% of the projects led to an open call a supplier could bid on ({pct(_p4['cost_5m_plus']['open_call'])} for projects of EUR 5M+)")
    need["WRITEUP.md"] += [_p4p]; need["DEMO.md"] += [_p4p]
    _vp = _p4["value_by_procedure"]
    need["HUB.md"] += [f"of {_p4['purchase_cups']:,} purchase projects, {pct(_p4['purchase_tendered_share'])} got a contract code (CIG) within 12 months, but {pct(_vp['direct award']['cig_share'])} of the {_vp['cigs']:,} contracts that followed were direct awards and only {_p4['purchase_open_call_share'] * 100:.1f}% of the projects led to an open call",
                       f"on OpenCUP's public list a median {_p4['purchase_median_days_from_public_list']:.0f} days before the contract"]
# sealed predictions (src/predictions.py, written once): the sha256 and counts quoted in WRITEUP and HUB must match the file
import hashlib
_pf = ROOT / "out/predictions_2026-11-28.md"
if _pf.exists():
    _pt = _pf.read_text(encoding="utf-8")
    _na, _nb = (int(re.search(rf"## {k}\..*?\((\d+)\)", _pt).group(1)) for k in "AB")
    _ph = [f"{_na} Polish plan lines with no call yet and {_nb} open re-tender windows with no call yet, each with the rate that applies. ",
           f"sha256 `{hashlib.sha256(_pf.read_bytes()).hexdigest()}`"]
    need["WRITEUP.md"] += _ph; need["HUB.md"] += _ph
need["WRITEUP.md"] += [f"{pct(g1['any_lead_90d_plus'])} at least 90 days before the call against {pct(g1['placebo_any_lead_90d_plus'])} placebo"]  # G1 long-lead placebo
# dataset size claims (tagline, mermaid, miner funnel) recomputed from the Viran dataset itself
from common import db
_c = db(); (nd, ntd), = _c.sql("select count(*), count(distinct tender_id) from d").fetchall(); (npr,), = _c.sql("select count(distinct tender_id) from n").fetchall()
need["WRITEUP.md"] += [f"{npr:,} procedures<br>{round(nd / 1000)}k documents", f"We read {round(nd / 1000):,},000 tender documents", f"{ntd:,} tenders with documents"]
need["WRITEUP.md"] += [f"{g1['buyers_capped_100']} of the {g1['calls']} buyers hit TED's 100-notice answer cap"]  # G1 undercount caveat
need["DEMO.md"] += [p3p, f"CUP registered {dd(ex.cup_date)}, tender {dd(ex.tender_date)}"]  # HUB opens Italy with the forward finding; the backward 30% stays in WRITEUP and DEMO
bad = [f"{d}: '{s}' missing" for d, ph in need.items() for s in ph if s not in (ROOT / d).read_text(encoding="utf-8")]
# reverse pass: every percentage in the docs must come from evidence, so a stale number left in one sentence fails too
OLD = {"hit_share_of_buyers_on_ted"}  # superseded by hit_share_all (atenos r2c denominator verdict): never a headline
def shares(o):
    if isinstance(o, dict): return [v for k, x in o.items() if k not in OLD for v in shares(x)]
    return [o] if isinstance(o, float) and 0 <= o <= 1 else []
ok = {f"{round(x * 100)}%" for j in (r1b, r2b, r2c, m14, p1, p2, g1, cup, cui, smis, p3['CZ-EU']) for x in shares(j)} | {pct(1 - r1b["share_loose_pin_upper_bound"])}  # "80% of calls arrive with no warning"
ok |= {f"{x * 100:.1f}%" for j in (r2b, r2c) for x in shares(j)}
ok |= {pct(x) for x in _y5.dropna()}  # p5 year leads
ok |= {pct(_k6['uploaded_before_tender']), pct(_k6['signed_before_tender'])}  # p6 KIMDIS
ok |= {pct(_t[k]) for k in ("hit_real_window", "hit_year_earlier", "tight_real_window", "tight_year_earlier")}  # r2d time placebo
ok |= {pct(la['share']), pct(lb['share']), pct(lb['placebo_share'])}
ok |= {f"{round(x * 100)}%" for x in shares(J("p4_cup_forward.json"))} if (EVID / "p4_cup_forward.json").exists() else set()
ok |= {f"{J('p4_cup_forward.json')['purchase_open_call_share'] * 100:.1f}%"} if (EVID / "p4_cup_forward.json").exists() else set()
# every % must sit inside a recomputed phrase (atenos flaw: a stray share-sized % passed the set check)
mer = [f"PIN rate {pct(r1b['share_tight_pin'])}]", f"R2 backtest {h} vs {pl}<br>live check {lh} vs {lp}]",
       f"<br>{pct(p1['share_in_plan'])} cite, median {p1['median_lead_days']:.0f} days]", f"any ancestor {pct(g1['any'])} vs {pct(g1['placebo_any'])}]"]
fv = f"{pct(p1['share_in_first_version'])} were already in the plan's first version, a median {p1['median_lead_days_first_version']:.0f} days ahead"
need["WRITEUP.md"] += mer + [f"the new rules add {pct(g1['added_beyond_pin'])} against {pct(g1['placebo_added_beyond_pin'])} placebo",
    f"the plan line alone covers {pct(p1['share_in_plan'])}", f"and {pct(p1['share_lead_under_14d'])} under 14 days",
    f"only **{round(100 * r1b['share_tight_pin'])}-{pct(r1b['share_loose_pin_upper_bound'])} had a matching PIN", f"({pct(r1b['share_tight_pin'])} with the same product class and title words, {pct(r1b['share_loose_pin_upper_bound'])} with a looser match)", f"About {pct(1 - r1b['share_loose_pin_upper_bound'])} of calls",
    f"under 20 calls show {pct(small['hit_strict'])} vs {pct(small['placebo_strict'])} ({small['n']} contracts), those with 100+ show {pct(big['hit_strict'])} vs {pct(big['placebo_strict'])} ({big['n']})",
    f"ended with no winner, {pct(mf['hit_tight'])} were followed", f"against {pct(ma['hit_tight'])} after a winner and {pct(mf['placebo_tight'])} placebo",
    f"{pct(p1['share_in_plan'])} cite a plan line", f"PIN alone: {pct(g1['pin_only'])}."]
need["DEMO.md"] += mer[:1] + mer[2:] + [f"Is {h} just big", fv]
need["HUB.md"] += [f"after a successful award and {pct(mf['placebo_tight'])} placebo", f"Beyond the {pct(g1['pin_only'])} with a PIN"]
_p2 = J("p2_plan_forward.json"); _k6 = J("p6_kimdis_req.json")
need["HUB.md"] += [f"{pct(_p2['share_tendered'])} of {_p2['lines']} plan lines became a call", f"public before the tender in {pct(_k6['uploaded_before_tender'])} of {_k6['found_in_kimdis']} cases (median {_k6['median_days_uploaded_before_if_before']:.0f} days)"]
need["DEMO.md"] += [f"{pct(_p2['share_tendered'])} of {_p2['lines']} plan lines became a call", f"public before the tender in {pct(_k6['uploaded_before_tender'])} of {_k6['found_in_kimdis']} cases (median {_k6['median_days_uploaded_before_if_before']:.0f} days)"]  # DEMO panel 1 and 3 script
_lw = pd.read_csv(EVID / "p1_plan_cases.csv"); _lw = _lw[_lw.iloc[:, 1] == "2026/BZP 00377138/01"].iloc[0]  # Lubawa example (HUB, DEMO)
need["WRITEUP.md"] += [f"of the {_vp['cigs']:,} contracts that followed those Italian purchase projects, {pct(_vp['direct award']['cig_share'])} were direct awards (median EUR {_vp['direct award']['median_eur']:,})"]
assert 0.4 < _vp["direct_award_eur_share_without_largest"] < 0.6, "WRITEUP says direct awards are about half the value without the largest contract"
_cz = pd.read_csv(EVID / "p4_cup_cases.csv"); _cz = _cz[_cz.CODICE_CUP == "H64D23002450006"].iloc[0]  # DEMO Italian case
need["DEMO.md"] += [f"project code H64D23002450006 (teacher training, EUR {float(_cz.COSTO_PROGETTO):,.0f}) on {dd(_cz.gen)}; its first contract, {_cz.cig}, came on {dd(_cz.pub)}, {_cz.lead_days:.0f} days later"]
need["DEMO.md"] += [f"{pct(p1['share_in_plan'])} of Polish national calls cite their plan line, public a median {p1['median_lead_days']:.0f} days before the call",
                    f"{pct(_vp['direct award']['cig_share'])} of the contracts after a PNRR project code were direct awards, and the project code was on OpenCUP's public list a median {_p4['purchase_median_days_from_public_list']:.0f} days before the contract"]
need["DEMO.md"] += [f"beyond the PIN {pct(g1['added_beyond_pin'])} vs {pct(g1['placebo_added_beyond_pin'])} placebo]", f"Counting all {_vp['cigs']:,} contracts that followed, not only the first, {pct(_vp['direct award']['cig_share'])} were direct awards; counted from OpenCUP's public list, not registration, the median lead is {_p4['purchase_median_days_from_public_list']:.0f} days"]  # senior batch: DEMO speaks the HUB genealogy form and names both Italy numbers
need["HUB.md"] += [f"PLN {_lw.iloc[9]:,.0f} civil-defence generator on {dd(_lw.iloc[7])}; the tender came on {dd(_lw.iloc[2])}"]
for d, ph in need.items():
    tx = (ROOT / d).read_text(encoding="utf-8")
    sp = [(m.start(), m.end()) for p in ph for m in re.finditer(re.escape(p), tx)]
    bad += [f"{d}: '{m.group()}' outside any checked phrase: ...{tx[max(0, m.start() - 50):m.end()]}" for m in re.finditer(r"\d+(?:\.\d+)?%", tx)
            if not any(a <= m.start() < b for a, b in sp)]
for d in need:
    bad += [f"{d}: '{p}' not derived from evidence/" for p in sorted(set(re.findall(r"\d+(?:\.\d+)?%", (ROOT / d).read_text(encoding="utf-8"))) - ok)]
# rule-card pairs quoted as "(n, d days)" or "(n tenders, median lead d days)" must match a card, formatted as report.py does
rc = pd.read_csv(EVID / "rule_cards.csv")
cards = {(str(r.n), f"{r.median_lead:.0f}") for r in rc.itertuples()}
wp = re.findall(r"\((\d+)(?: tenders)?, (?:median lead )?(\d+) days\)", (ROOT / "WRITEUP.md").read_text(encoding="utf-8"))
bad += [f"WRITEUP.md: card '({a}, {b} days)' matches no rule card" for a, b in wp if (a, b) not in cards]
n = sum(map(len, need.values()))
print(f"claim check: {n} phrases, {len(wp)} card pairs, every % in the docs traced to evidence/, {len(bad)} problems")
print("\n".join(bad)); sys.exit(1 if bad else 0)
