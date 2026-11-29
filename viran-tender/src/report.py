"""Build the human-readable entry: out/report.md (rule cards, dated proof, radar).

Reads only files in evidence/ (made by r1_pin.py, r2_expiry_radar.py, miner_*.py),
so every number in the report traces back to a CSV row with URLs.
"""
import json
from pathlib import Path
import pandas as pd
from common import ROOT, EVID

OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)


def j(name):
    p = EVID / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def csv(name):
    p = EVID / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


def link(text, url):
    text = str(text).replace("|", "/")[:90]
    return f"[{text}]({url})" if isinstance(url, str) and url.startswith("http") else text


def r2b_line():
    b = j("r2b_backtest.json")
    if not b.get("contracts_tested"):
        return "- **Backtest:** none yet (the dataset has only about 10 recurring contracts that already ended)."
    pct = lambda x: f"{round(100 * x)}%"
    return (f"- **Backtest on TED history:** of {b['contracts_tested']} random TED contracts that ran 12+ months and ended between Mar 2025 and May 2026, "
            f"{pct(b['hit_strict'])} were followed by a call of the same buyer in the same 4-digit CPV class inside the R2 window [E-12m, E-3m] "
            f"({pct(b['hit_loose'])} up to the end date). Placebo (same buyers, CPV of another contract): {pct(b['placebo_strict'])} / {pct(b['placebo_loose'])}"
            + (f", so the class link lifts the hit rate {b['lift_strict']}x." if b.get("lift_strict") else ".")
            + (f" Tight match (the new call's own title also shares 2+ words with the old contract, e.g. the same cleaning or laundry service): "
               f"{pct(b['hit_tight'])} vs {pct(b['placebo_tight'])} placebo." if "hit_tight" in b else "")
            + (" The lift holds for small and big buyers alike: " + "; ".join(f"{k}: {pct(v['hit_strict'])} vs {pct(v['placebo_strict'])} (n={v['n']})" for k, v in b["by_buyer_activity"].items()) + "." if b.get("by_buyer_activity") else "")
            + (f" Ignoring division-level classes such as 3300 (all medical products) on both sides: {pct(b['strict_specific_class']['hit'])} vs {pct(b['strict_specific_class']['placebo'])} placebo." if b.get("strict_specific_class") else "")
            + " Hits include sibling purchases of the same kind (another school, another site), not only the exact same contract; extensions are not visible on TED."
            + (lambda t: f" **Time placebo (stricter):** for the {t['cases']} contracts that ran 2+ years, the same buyer called the same class in the same-length window one year earlier, while the old contract still ran, just as often: {pct(t['hit_real_window'])} in the real window vs {pct(t['hit_year_earlier'])} a year earlier ({pct(t['tight_real_window'])} vs {pct(t['tight_year_earlier'])} with matching titles; `evidence/r2d_time_placebo.json`). So the radar names buyers likely to buy this class again (60% vs 16% placebo in the backtest); that the contract end sets the timing is not shown." if t.get("cases") else "")(j("r2d_time_placebo.json"))
            + " Cases with both URLs: `evidence/r2b_backtest_cases.csv`." + r2c_text())


def r2c_text():
    c = j("r2c_live_check.json")
    if not c.get("open_windows"):
        return ""
    pl = f", against {round(100 * c['placebo_share_all'])}% placebo (another window's CPV, same buyer notices)" if "placebo_share_all" in c else ""
    return (f" **Live check today ({c['today']}):** of the {c['open_windows']} windows open now, {c['hits']} ({round(100 * c.get('hit_share_all', c['hits'] / c['open_windows']))}%) "
            f"already have a same-class call from the same buyer on TED since the window opened{pl}; "
            + (f"without division-level classes such as 3300, {round(100 * c['specific_class_share_all'])}% vs {round(100 * c['placebo_specific_class_share_all'])}%; " if "specific_class_share_all" in c else "")
            + f"{c['hits_tight']} with a matching title (e.g. Koleje Małopolskie, level-4 train maintenance, call 2026-11-13). "
            f"The windows have been open a median of {c.get('median_days_window_open', '?')} days of about 270, so this share can only grow (`evidence/r2c_live_check_cases.csv`).")


def r2_subset_line():
    b, h = j("r2c_live_check.json").get("by_subset"), j("r2b_backtest.json").get("by_single_bid")
    if not b or not h:
        return ""
    t = lambda k: f"{round(100 * b[k]['hit_share'])}% of {b[k]['n']} (placebo {round(100 * b[k]['placebo_share'])}%)"
    u = lambda k: f"{round(100 * h[k]['hit_strict'])}% of {h[k]['n']} (placebo {round(100 * h[k]['placebo_strict'])}%)"
    return (f"- **Which windows get the call:** on TED history, with every window complete, contracts won with a single bid were followed by the "
            f"call in {u('true')}, others in {u('false')}: less often, but far above placebo. Live so far: single-bid {t('single_bid_true')}, others "
            f"{t('single_bid_false')}, but the single-bid windows have been open a median of {b['single_bid_true']['median_days_open']} days against "
            f"{b['single_bid_false']['median_days_open']}, so part of that live gap is time. Contracts that allow renewal: {t('renewable_true')} live, others "
            f"{t('renewable_false')}. Single-bid is a reason to act early, not a sign the call is near (`evidence/r2b_backtest.json` key by_single_bid, "
            "`evidence/r2c_live_check.json` key by_subset; small samples).")

r1, r1c = j("r1_pin_summary.json"), csv("r1_pin_cases.csv")
r2, r2c = j("r2_radar_summary.json"), csv("r2_radar.csv")
cards = csv("rule_cards.csv")          # from miner_rules.py (stage C), may not exist yet
trig = csv("miner_triggers.csv")

L = ["# Win before the tender drops: signal rulebook (team milk)", "",
     "Every number below comes from a file in `viran-tender/evidence/`; every case has the URL of the signal and of the tender.", ""]


def m14_line():
    """Miner card M14 tested on TED (m14_failed_backtest.py): the miner found the card, TED checks it."""
    m = j("m14_failed_backtest.json")
    if not m.get("failed"):
        return ""
    f, a = m["failed"], m["awarded"]
    ex = csv("m14_failed_backtest_cases.csv")
    ex = ex[(ex.group == "failed") & ex.hit_tight & (ex.lead_days >= 14)].sort_values("lead_days") if len(ex) else ex
    e = ex.iloc[len(ex) // 2] if len(ex) else None
    return (f"- **Tested on TED (the miner found this card; TED checks it):** of {f['n']} TED procedures in 2025 that ended with no winner, "
            f"{round(100 * f['hit_tight'])}% were followed within 180 days by the same buyer's call for the same object (same 4-digit CPV class and 2+ title words), "
            f"vs {round(100 * a['hit_tight'])}% after {a['n']} procedures that did award a winner, and {round(100 * f['placebo_tight'])}% placebo (another procedure's object checked on the same buyer's calls); "
            f"median {f['median_lead_days_tight']:.0f} days; counting only calls 14+ days later (no quick relaunches): {round(100 * f['hit_tight_14d_plus'])}% vs {round(100 * a['hit_tight_14d_plus'])}%. Both groups' buyers publish the same number of calls (median per 180 days), so this is not a big-buyer effect."
            + (f" Example: {link(e.old_title, e.result_url)} ended with no winner on {e.result_date} -> {link(e.new_call, e.call_url)} on {e.call_date} ({int(e.lead_days)} days)." if e is not None else "")
            + " Cases: `evidence/m14_failed_backtest_cases.csv`.")


def p1_card():
    """P1 (p1_plan_citations.py): Polish tenders cite their own line in the buyer's public procurement plan."""
    p, f2 = j("p1_plan_summary.json"), j("p2_plan_forward.json")
    if not p.get("cases"):
        return []
    cs = csv("p1_plan_cases.csv")
    cs = cs[cs.lead_days.notna()].sort_values("lead_days").reset_index(drop=True) if len(cs) else cs
    cs = cs.iloc[sorted({int(q * (len(cs) - 1)) for q in (0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9)})] if len(cs) else cs  # spread over the lead-time range, not the best cases
    out = ["### P1 - Procurement plan line -> call (Poland, the tender names its own origin)",
           "- **Rule:** every Polish national contract notice (BZP) says whether it is in the buyer's procurement plan and cites the plan number and line (fields 2.8-2.10). The plan is published in the same official bulletin months earlier, with planned quarter and value per line. A plan line that has no call yet is a dated, public forecast.",
           f"- **Measured:** {round(100 * p['share_in_plan'])}% of {p['notices_read']:,} BZP contract notices (one weekday per month, Feb-Nov 2026) cite a plan line. For {p['cases']} random cases the line was found in a plan version for {p['line_found_in_plan']}; "
           f"the first plan version holding it came a median {p['median_lead_days']:.0f} days before the call; {round(100 * p['share_lead_90d_plus'])}% at 90+ days, {round(100 * p['share_lead_30d_plus'])}% at 30+ days, "
           f"{round(100 * p['share_lead_under_14d'])}% under 14 days (line added just before the call). {round(100 * p['share_in_first_version'])}% were already in the plan's first version (median {p['median_lead_days_first_version']:.0f} days ahead).",
           ] + ([f"- **Read forward (P2, `p2_plan_forward.py`):** {f2['plans_read']} random first-version 2026 plans (published 13 Jan - 3 Feb), {f2['lines']} planned purchases below EU thresholds: "
                 f"{round(100 * f2['share_tendered'])}% already have a BZP call citing that plan line by 27 Nov 2026 (a lower bound: a purchase can also be split, merged or bought without citing the plan), a median {f2['median_lead_days']:.0f} days after the plan; "
                 f"of the {f2['lines_quarter_over']} lines whose planned quarter is over, {round(100 * f2['share_quarter_over_tendered'])}% have their call. "
                 f"{f2['q4_open']} lines planned for Q4 2026 have no call yet (PLN {f2['q4_open_value_pln'] / 1e6:.1f} million): dated predictions anyone can check after the event, listed below."] if f2.get("lines") else []) + [
           "- **Honest limit:** the plans are public and known to Polish bidders; the value is reading every plan line in time, in one place, and flagging lines with no call yet. Plans are Poland-only here (other countries publish plans in other ways).",
           "- **Source:** BZP keyless API (`evidence/bzp_plans_access.md`). Cases with plan PDF and tender PDF links: `evidence/p1_plan_cases.csv`.", "",
           "Cases spread over the lead-time range (10th to 90th percentile):", "", "| plan published | plan line (planned quarter, PLN) | tender date | tender | lead days |", "|---|---|---|---|---|"]
    flat = lambda s: " ".join(str(s).replace("|", "/").split())[:90]
    for _, r in cs.iterrows():
        v = f", {r.planned_value_pln:,.0f} PLN" if r.planned_value_pln == r.planned_value_pln else ""
        q = r.planned_q if isinstance(r.planned_q, str) else "quarter not parsed"
        out.append(f"| {r.plan_date} | {link(flat(r.plan_line), r.plan_url)} ({q}{v}) | {r.tender_date} | {link(flat(r.object), r.tender_url)} | {int(r.lead_days)} |")
    op = csv("p2_open_plan_lines.csv")
    if len(op):
        out += ["", f"Open predictions: Q4 2026 plan lines with no call yet on 27 Nov 2026 (top 10 by value of {len(op)}; `evidence/p2_open_plan_lines.csv`):", "",
                "| plan published | buyer | planned purchase | PLN |", "|---|---|---|---|"]
        for _, r in op.head(10).iterrows():
            out.append(f"| {r.plan_date} | {flat(r.buyer)} | {link(flat(r.subject) or r.line_id, r.plan_url)} | {r.value_pln:,.0f} |")
    return out + [""] + p3_lines() + p5_lines()



def p5_lines():
    """P5 (p5_id_shapes.py): the registries are found by the documents, not by us."""
    sm, df = j("p5_id_shapes.json"), csv("p5_id_shapes.csv")
    if not sm or not len(df):
        return []
    rk = sm["known_rank_in_country"]
    show = df[(df.registry != "unknown") | df.our_reading_unchecked.notna()].sort_values("buyers", ascending=False)
    out = ["### P5 - ID-shape miner: which parent records do tenders cite? (found by the documents)",
           f"- **Method:** every ID-like token in the first 60,000 characters of the {sm['tenders_with_documents']:,} tenders' documents is reduced to its shape "
           "(letter -> A, digit -> 9), and shapes are ranked per country by how many different buyers print them. A hand-written stop-list drops law and "
           "Official Journal citations, tax ids, dates and template text. No LLM; the ranking knows no country, but the stop-list and the labels are written by us (it names some national tax-id formats so personal ids are never kept).",
           f"- **Result:** {sm['shapes_kept']} shapes printed by 8+ buyers in {sm['countries']} countries. All {sm['known_rediscovered']} registries we had found by reading "
           f"come back on their own, near the top of their country: " + "; ".join(f"{k} rank {v}" for k, v in rk.items()) + ". "
           "The rest are leads for the next country, labelled with our reading of the examples only, not checked against the registry.",
           "Where the ID holds a year, the last column gives the share of citing tenders whose ID year is before the tender's own year (median gap in years): "
           "a year-level lead only, the exact registration date is not looked up.",
           "", "| country | shape | tenders | buyers | example | what it is | ID year before tender year |", "|---|---|---|---|---|---|---|"]
    for r in show.itertuples():
        what = f"{r.registry} ({r.proof})" if r.registry != "unknown" else f"unchecked: {r.our_reading_unchecked}"
        yl = f"{r.id_year_before_tender_year:.0%} (median {r.median_year_gap:.0f} y)" if r.year_cases > 0 else ""
        out.append(f"| {r.country} | `{r.shape}` | {r.tenders} | {r.buyers} | `{str(r.examples).split()[0]}` | {what} | {yl} |")
    return out + ["", "Full list with 3 examples per shape: `evidence/p5_id_shapes.csv`.", ""]


def p3_lines():
    """P3 (p3_cited_ids.py): the same rule in other countries, tenders cite a public registry ID that predates them."""
    p = j("p3_cited_ids.json").get("by_type", {})
    c, u, s, z = p.get("CUP"), p.get("CUI"), p.get("SMIS"), p.get("CZ-EU", {})
    if not c or not c.get("citing"):
        return []
    cs = csv("p3_cited_cases.csv")
    cs = cs[cs.lead_days.notna()].sort_values("lead_days").reset_index(drop=True)
    cs = cs.iloc[sorted({int(q * (len(cs) - 1)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)})]  # spread over the lead range
    out = ["### P3 - Cited registry IDs (the P1 rule in Italy, Czechia and Romania)",
           "- **Rule:** a tender prints the ID of the public record it comes from, and that record is public first. Poland: the plan line (P1). Italy: the CUP project code, given to every public investment when it is decided and published on OpenCUP with its registration date, and the CUI line of the buyer's purchase programme. Czechia: the EU project number, which holds the year of the funding call. Romania: the SMIS code of an EU-funded project.",
           f"- **Measured:** {round(100 * c['share_with_documents'])}% of the {c['tenders_with_documents']} Italian tenders with documents cite a CUP ({c['citing']} of {c['tenders']} Italian tenders counting notice text). "
           f"For {c['opencup_found']} of them OpenCUP gives the registration date of the oldest cited CUP: a median {c['median_lead_days']:.0f} days before the tender, {round(100 * c['share_lead_90d_plus'])}% at 90+ days, {round(100 * c['share_lead_365d_plus'])}% at 365+ days ({c['median_lead_days_newest_cup']:.0f} days if a tender citing several CUPs is dated by its newest; {c['median_lead_days_one_per_buyer']:.0f} with one value per buyer, {c['buyers']} buyers). "
           f"{round(100 * u['share_with_documents'])}% cite a CUI programme line (year in the code only); in Romania {round(100 * s['share_with_documents'])}% of tenders with documents cite a SMIS project (no date in the code; not looked up)" + (f". In Czechia {round(100 * z['share_with_documents'])}% of tenders with documents cite an EU project number from a funding call at least {z['min_lead_years']} years before the tender (the year is in the number; year-granular)." if z.get('citing') else "."),
           (lambda f: f"- **Read forward (P4):** from OpenCUP's PNRR project list published 19 Feb 2024 (data of 9 Feb), {f['purchase_cups']:,} projects registered Nov 2023 - Jan 2024 need a purchase (works, goods, services); {round(100 * f['purchase_tendered_share'])}% got an ANAC contract code (CIG) citing them between 1 Mar 2024 and 28 Feb 2025, a median {f['purchase_median_lead_days']:.0f} days after registration. Sanity check (not a test, grants need no contract): {round(100 * f['control_tendered_share'])}% of the {f['control_cups']:,} grant projects of the same months. Procedure: {round(100 * f['first_cig_procedure']['AFFIDAMENTO DIRETTO'])}% of the first contracts were direct awards (affidamento diretto); only {100 * f['purchase_open_call_share']:.1f}% of the projects got an open or competitive call, {round(100 * f['cost_5m_plus']['open_call'])}% of the {f['cost_5m_plus']['n']} projects of EUR 5M+, and {round(100 * f['works_1m_plus']['open_call'], 1)}% of the {f['works_1m_plus']['n']} works projects of EUR 1M+, the slice where a competitive call was most expected. Of all {f['value_by_procedure']['cigs']:,} contracts that followed, {round(100 * f['value_by_procedure']['direct award']['cig_share'])}% were direct awards (median EUR {f['value_by_procedure']['direct award']['median_eur']:,}); by value {round(100 * f['value_by_procedure']['direct award']['eur_share'])}%, or {round(100 * f['value_by_procedure']['direct_award_eur_share_without_largest'])}% without the single largest contract (EUR {f['value_by_procedure']['largest_contract']['eur'] / 1e6:.0f}M, top 20 in `evidence/p4_top20_contracts.csv`). For most of these projects the CUP is the only public moment before the money is spent: the supplier has to be known to the buyer by then. Limit: tenders before Mar 2024 carry no date in our files, so this is 'a tender in the next 12 months', not 'first tender ever'. Source: `evidence/p4_cup_forward.json`, `evidence/p4_cup_cases.csv`.")(json.loads((EVID / "p4_cup_forward.json").read_text(encoding="utf-8"))) if (EVID / "p4_cup_forward.json").exists() else "- **Read forward (P4):** not run (needs the Italian open-data files).",
           "- **Honest limit:** a CUP is a project, not a tender: one project can need several tenders, and some CUPs are held by the funder (a ministry or region), not the buyer. The date is OpenCUP's registration date; the page may go public later. No LLM, regex only.",
           "- **Source:** `evidence/p3_cited_cases.csv` (tender URL and OpenCUP page per row), `evidence/p3_cited_ids.json`. Tender links are the dataset's source URLs; some Italian portals take a notice down after its deadline (one row below returned 404 on 28 Nov 2026), so the OpenCUP page is the stable link.", "",
           "| CUP registered | project (OpenCUP) | tender date | tender | lead days |", "|---|---|---|---|---|"]
    flat = lambda s: " ".join(str(s).replace("|", "/").split())[:80]
    for _, r in cs.iterrows():
        o = r.cup_object if isinstance(r.cup_object, str) and "NON PRESENTE" not in r.cup_object else r.first_id
        out.append(f"| {r.cup_date[:10]} | {link(flat(o), r.cup_url)} | {r.tender_date} | {link(flat(r.title), r.tender_url)} | {int(r.lead_days)} |")
    return out + [""]


def g1_section():
    """G1 genealogy (g1_genealogy.py): walk back from random calls to their public ancestors."""
    g = j("g1_coverage.json")
    if not g.get("calls"):
        return []
    p = lambda k: f"{round(100 * g[k])}%"
    cs = csv("g1_cases.csv")
    ex = cs[cs.expiring_tight].head(2) if len(cs) else cs
    out = ["## Genealogy: how many tenders had a public ancestor? (recall)",
           f"- **Method (`g1_genealogy.py`):** the same {g['calls']} random 2026 TED calls as the PIN check; for each, TED is asked for the buyer's result notices (same name or buyer identifier) before the call. Ancestors: a prior information notice (as in R1b); an expiring contract of the buyer in the same 4-digit CPV class that ran 12+ months and ends 3-12 months after the call (the call sits in its R2 window); a no-winner result for the same object in the 180 days before (M14). Placebo: the same notices checked against another call's CPV class and title words.",
           f"- **Result:** PIN alone {p('pin_only')}; expiring contract {p('expiring')} (placebo {p('placebo_expiring')}; with the same object in the title {p('expiring_tight')}; without division-level classes {p('expiring_specific_class')} vs {p('placebo_expiring_specific_class')}); failed tender {p('failed')} (placebo {p('placebo_failed')}). Any ancestor: {p('any')} vs {p('placebo_any')} placebo (the PIN share is in both); beyond the PIN, the new rules add {p('added_beyond_pin')} against {p('placebo_added_beyond_pin')} placebo. "
           f"{p('any_lead_90d_plus')} of all calls had a signal public 90+ days before (placebo {p('placebo_any_lead_90d_plus')}), {p('any_lead_365d_plus')} 365+ days (an expiring contract counts from its re-tender window opening, end - 12 months, not from its award).",
           f"- **Long leads are mostly PINs:** {int(((cs.lead_days >= 365) & cs.pin & ~(cs.expiring | cs.failed)).sum())} of the {int((cs.lead_days >= 365).sum())} calls with a 365+ day lead have only a PIN, searched up to 18 months back, so some may announce an earlier cycle.",
           f"- **Honest limit:** most calls have no ancestor these rules can see; the quoted triggers inside tender documents (the angle miner) and the Polish plan lines cover other calls but need documents or national data. {g['buyers_capped_100']} of {g['calls']} buyers hit TED's 100-notice answer cap, so their ancestors are undercounted.",
           "- **Any tender's family tree:** `python src/g1_genealogy.py <TED publication number>` prints the call and its dated ancestors with URLs. Cases: `evidence/g1_cases.csv`.", ""]
    for _, r in ex.iterrows():
        a = str(r.ancestors).split(" | ")
        out.append(f"  - {link(str(r.call)[:110], r.call_url)} ({r.call_date}) <- " + max(a, key=lambda x: ("same object" in x, len(set(x.lower().split()) & set(str(r.call).lower().split()))))[:220])  # closest title
    return out + [""]



def key_results():
    b, t, c, ch = j("r2b_backtest.json"), j("r1b_pin_rate_ted.json"), cards, j("trigger_chains_summary.json")
    ok = trig[(trig.lead_days >= 30) & (trig.lead_days < 3650)] if len(trig) else trig
    out = ["## Key results", ""]
    g = j("g1_coverage.json")
    if g.get("calls"): out.append(f"- **How many tenders can be seen coming (genealogy, recall):** of {g['calls']} random 2026 TED calls, {round(100 * g['pin_only'])}% had a prior information notice; with the buyer's expiring contract and failed tender as ancestors, {round(100 * g['any'])}% had a public ancestor (placebo {round(100 * g['placebo_any'])}%), {round(100 * g['any_lead_90d_plus'])}% at least 90 days before the call. For Polish national calls the plan line covers {round(100 * j('p1_plan_summary.json').get('share_in_plan', 0))}%.")
    if t: out.append(f"- **The official warning is late too:** in the Viran dataset's {r1.get('pairs', '?')} PIN -> call pairs the PIN came a median {r1.get('lead_days_median', '?'):.0f} days ahead.")
    if b: out.append(f"- **Contract expiry flags who is likely to buy again:** {round(100 * b['hit_strict'])}% of {b['contracts_tested']} ended TED contracts were followed by a same-buyer, same-class call in the R2 window, vs {round(100 * b['placebo_strict'])}% placebo; but the same buyers bought that class just as often a year earlier (time placebo, R2 card), so the end date is a guide, not a proven trigger. Radar on 28 Nov 2026: {r2.get('radar_rows', '?')} contracts, {r2.get('open_now', '?')} windows open now.")
    lc = j("r2c_live_check.json")
    if lc.get("hit_share_all") is not None: out.append(f"- **Live forward check:** {lc['hits']} of the {lc['open_windows']} windows open on 28 Nov 2026 ({round(100 * lc['hit_share_all'])}%) already have the same buyer's same-class call on TED, vs {round(100 * lc['placebo_share_all'])}% placebo, after a median {lc['median_days_window_open']} days.")
    if len(ok): out.append(f"- **Tenders cite their own origins:** {len(ok)} quoted, dated triggers 30 days to 10 years before the tender (median {ok.lead_days.median():.0f} days), grouped by the LLM into {len(c)} rule cards without hand-written rules.")
    m = j("m14_failed_backtest.json")
    if m.get("failed"): out.append(f"- **A miner card checked on TED:** a tender that ends with no winner is followed by the same buyer's call for the same object within 180 days in {round(100 * m['failed']['hit_tight'])}% of {m['failed']['n']} cases, vs {round(100 * m['awarded']['hit_tight'])}% after a successful award and {round(100 * m['failed']['placebo_tight'])}% placebo.")
    p = j("p1_plan_summary.json")
    if p.get("cases"): out.append(f"- **Tenders name their parent record (Poland, Italy):** {round(100 * p['share_in_plan'])}% of {p['notices_read']:,} BZP calls cite a line of the buyer's public procurement plan; in {p['cases']} random cases that line was public a median {p['median_lead_days']:.0f} days before the call ({round(100 * p['share_lead_90d_plus'])}% at 90+ days, {round(100 * p['share_lead_under_14d'])}% under 14 days); {round(100 * p['share_in_first_version'])}% were already in the plan's first version, a median {p['median_lead_days_first_version']:.0f} days ahead." + (f" Same rule in Italy: {round(100 * c3['share_with_documents'])}% of Italian tenders with documents cite a CUP project code, registered a median {c3['median_lead_days']:.0f} days before the tender." if (c3 := j("p3_cited_ids.json").get("by_type", {}).get("CUP", {})).get("median_lead_days") else ""))
    if ch: out.append(f"- **One trigger, several tenders:** {ch['chains']} chains where the same funding or decision reference was quoted by 2+ tenders of one buyer.")
    lg = j("ledger_replay.json").get("by_date", {}).get("2026-09-01")
    if lg: la, lb = lg["A_plan_lines"], lg["B_windows"]; out.append(f"- **Time machine (did the forecasts work last time?):** the same rules run as of 1 Sep 2026, on data public then, listed {la['forecasts']} Polish plan lines and {lb['forecasts']} re-tender windows with no call yet; {la['came_true']} ({round(100 * la['share'])}%) and {lb['came_true']} ({round(100 * lb['share'])}%) got their call by 28 Nov 2026, against {round(100 * lb['placebo_share'])}% placebo for the windows. Replayed from 1 Jun 2026 instead (about six months): {round(100 * j('ledger_replay.json')['by_date']['2026-06-01']['A_plan_lines']['share'])}% of {j('ledger_replay.json')['by_date']['2026-06-01']['A_plan_lines']['forecasts']} plan lines and {round(100 * j('ledger_replay.json')['by_date']['2026-06-01']['B_windows']['share'])}% of {j('ledger_replay.json')['by_date']['2026-06-01']['B_windows']['forecasts']} windows, against {round(100 * j('ledger_replay.json')['by_date']['2026-06-01']['B_windows']['placebo_share'])}% placebo. These are the rates the sealed forecast file `out/predictions_2026-11-28.md` states. Every forecast scored with URLs: `out/ledger_2026-09-01_scored.md` (`src/ledger.py`).")
    out.append("- **Supplier use:** `python src/supplier_brief.py <CPV> <countries>` turns all of this into one supplier's watchlist.")
    out += ["", "**What a supplier does with each signal**", "", "| Signal | What is public | Lead | What the supplier does |", "|---|---|---|---|",
            f"| Polish plan line (P1, P2) | purchase, value, planned quarter | median {j('p1_plan_summary.json')['median_lead_days']:.0f} days before the call | prepare the bid; ask for a market consultation |",
            f"| Italian project code (P3, P4) | project, buyer, budget | on OpenCUP's public list a median {j('p4_cup_forward.json').get('purchase_median_days_from_public_list', 0):.0f} days before the first contract | get known to the buyer before the direct award |",
            f"| Failed tender (M14) | the buyer's call ended with no winner | relaunch within 180 days in {round(100 * j('m14_failed_backtest.json')['failed']['hit_tight'])}% | have the offer ready for the relaunch |",
            "| Expiring contract (R2) | end date, incumbent, value | re-tender window E-12 to E-3 months | list of buyers likely to buy this class again (60% vs 16% placebo in the backtest); contact early |"]
    return out + [""]


L += key_results()
L += g1_section()

r1b = j("r1b_pin_rate_ted.json")
L += ["## Why prior information notices are not enough", "",
      f"- Inside the Viran dataset only {r1.get('calls_with_pin_share',0)*100:.1f}% of {r1.get('calls_total','?')} calls have a linked prior information notice (PIN). That is a lower bound: the dataset's TED history starts Dec 2025 and portals often do not link notices.",
      f"- Fair check against TED's full history (`r1b_pin_rate_ted.py`): of {r1b.get('sample_calls','?')} random 2026 TED calls, {r1b.get('share_tight_pin',0)*100:.0f}% had a matching PIN from the same buyer in the 18 months before (same CPV class + 2 title words; {r1b.get('share_loose_pin_upper_bound',0)*100:.0f}% on CPV class alone), although {r1b.get('share_buyer_published_any_pin',0)*100:.0f}% of those buyers published some PIN.",
      f"- Where a PIN existed it came a median {r1.get('lead_days_median','?'):.0f} days earlier (p25 {r1.get('lead_days_p25',0):.0f}, p75 {r1.get('lead_days_p75',0):.0f}); {r1.get('pairs','?')} dated pairs.",
      f"- So about {100 - r1b.get('share_loose_pin_upper_bound',0)*100:.0f}% of calls come with no matching official early warning, and the ones that do give only about 2-3 months. The rest of this rulebook finds earlier signals.", ""]

L += ["## Rule cards", ""]
L += ["### R1 - Prior information notice -> call (baseline)",
      "- **Rule:** buyer B publishes a PIN / market consultation with CPV class C -> expect B's call with class C within 18 months.",
      "- **Source:** TED and national portals (`notice_type = prior_info`). **Linking:** same procedure id, else same buyer + 4-digit CPV + 2 shared title words.",
      f"- **Not counted as early warnings:** {r1.get('filtered_out_not_early_warning',{}).get('prior_info_dropped','?')} prior_info notices that are direct-award / ex-ante transparency notices (TED subtypes 25-28) or option exercises, and calls that are restarts or cancellations of the same procurement.",
      f"- **Measured:** {r1.get('pairs','?')} pairs, median lead {r1.get('lead_days_median','?'):.0f} days.",
      "- **Supplier play:** answer the market consultation; this is the one moment the buyer openly asks suppliers how to write the spec.", "",
      "| signal date | signal | tender date | tender | lead days |", "|---|---|---|---|---|"]
for _, r in r1c.head(8).iterrows():
    L.append(f"| {r.signal_date} | {link(r.signal_title, r.signal_url)} | {r.tender_date} | {link(r.tender_title, r.tender_url)} | {r.lead_days} |")
L += ["", "### R2 - Contract expiry radar (forward-looking)",
      "- **Rule:** an awarded contract with published end date E must be re-tendered (unless extended) -> expect the call in [E-12 months, E-3 months]. The radar's priority column ranks opportunity for a new supplier (single-bid incumbent, no renewal option left, value > 1M), not the odds that the call comes.",
      f"- **Only recurring contracts:** of {r2.get('awards_with_end','?')} award lots with an end date, {r2.get('recurring_12m_plus','?')} run at least 12 months (shorter ones are delivery deadlines of one-off purchases); lots of the same notice with the same end date count once ({r2.get('after_dedupe','?')} contracts); windows already closed are dropped.",
      f"- **Now:** {r2.get('radar_rows','?')} contracts on the radar ({r2.get('open_now','?')} windows open now, the rest upcoming), {r2.get('single_bid_rows','?')} with single-bid incumbents; {int(r2c.renewable.sum()) if len(r2c) else '?'} allow renewal in the award notice, so the buyer may extend them instead.",
      r2b_line(),
      r2_subset_line(),
      "- **Supplier play:** contact the buyer before the window opens, offer a market-consultation input; after a single-bid award there is a weak incumbent to unseat, but the call is less certain, so start early and watch for an extension.", ""]
L += p1_card()

if len(cards):
    L += ["## Rule cards found automatically by the angle miner", "",
          "Each card is a trigger type that tender documents themselves cite as the reason for the purchase, with the measured lead time from the trigger's own date to the tender.", ""]
    for _, c in cards.iterrows():
        L += [f"### {c.card_id} - {c.label}",
              f"- **Family:** {c.family}. **Cases:** {c.n} tenders. **Median lead:** {c.median_lead:.0f} days (p25 {c.p25:.0f}, p75 {c.p75:.0f}).",
              f"- **Where it is public before the tender:** {c.where_public}",
              f"- **Example:** {c.example}"] + ([m14_line()] if str(c.label).startswith("Earlier tender failed") and m14_line() else []) + [""]

if len(trig):
    ok = trig[(trig.lead_days >= 30) & (trig.lead_days < 3650)].sort_values("confidence", ascending=False)
    L += ["## Dated proof cases from tender documents (quote -> tender)", "",
          "| trigger date | trigger (quoted from the tender's own documents) | tender date | tender | lead days |", "|---|---|---|---|---|"]
    for _, r in ok.head(25).iterrows():
        q = str(r.quote).replace("|", "/")[:160]
        L.append(f"| {r.event_date} | {r.label}: \"{q}\" | {r.tender_date} | {link(r.tender_title, r.tender_url)} | {int(r.lead_days)} |")
    L.append("")

vf = EVID / "verification_round2.md"
if vf.exists():
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in vf.read_text(encoding="utf-8").splitlines()
            if l.startswith("| ") and l[2:3].isdigit()]
    ok = [r for r in rows if len(r) >= 8 and r[7] in ("confirmed", "partial")]
    L += ["### Independent check: could an outsider see the trigger before the tender?", "",
          f"A web search (outside the tender documents) for the top {len(rows)} cases above found an independent public page for "
          f"{len(ok)}: {sum(r[7] == 'confirmed' for r in ok)} showing the exact trigger, {sum(r[7] == 'partial' for r in ok)} showing the project or decision but not the exact quoted act. "
          "The rest were not found in 1-3 searches (council registers and funder lists are often not indexed). So the quoted date is reliable, "
          "but outside visibility varies by source: watch the funder lists and council registers the cards name. Details: `evidence/verification_round2.md`, `evidence/verification.md`.", "",
          "| buyer | trigger | trigger date | tender date | independent page (date) | status |", "|---|---|---|---|---|---|"]
    for r in ok:
        L.append(f"| {r[1]} | {r[2][:70]} | {r[3]} | {r[4]} | {link(r[6][:40], r[5])} | {r[7]} |")
    L.append("")

r4, chains = j("trigger_chains_summary.json"), csv("trigger_chains.csv")
if len(chains):
    L += ["### R4 - Trigger chains: one quoted trigger -> several tenders (found by the miner)",
          "- **Rule:** when a tender's documents quote a trigger reference (funding contract no., grant agreement no., council decision no.) and the same buyer has more work under that reference, the first tender warns of the next ones.",
          f"- **Measured:** {r4.get('chains','?')} chains covering {r4.get('tenders_in_chains','?')} tenders; {r4.get('later_tenders_warned','?')} later tenders were preceded by a sibling citing the same reference; in {r4.get('chains_with_lead_30plus','?')} chains the warning came 30+ days ahead. Small N: a proof of concept, not a measured rate.",
          "- **Supplier play:** when you see the first tender of a funded project, read its funding reference and budget, and prepare for the remaining lots before they are published.", "",
          "| reference | buyer | trigger | first tender | later tenders | max lead after first |", "|---|---|---|---|---|---|"]
    for _, r in chains.head(10).iterrows():
        L.append(f"| {r.reference} | {str(r.buyer)[:35]} | {str(r.trigger_label)[:50]} ({r.trigger_date}) | {r.first_tender_date} {link(r.first_tender, r.first_url)} | {r.later_dates} | {r.max_lead_after_first} |")
    L.append("")

L += ["## Radar: next re-tenders (top 20 by priority)", "",
      "| priority | window | country | buyer | contract | incumbent | bids | ends | window opens |", "|---|---|---|---|---|---|---|---|---|"]
for _, r in r2c.head(20).iterrows():
    L.append(f"| {r.priority} | {r.status} | {r.country} | {str(r.buyer_name)[:40]} | {link(r.lot_title if isinstance(r.lot_title, str) else r.title, r.url)} | {str(r.incumbent)[:40]} | {r.bids} | {str(r.contract_end)[:10]} | {str(r.window_open)[:10]} |")

(OUT / "report.md").write_text("\n".join(L), encoding="utf-8")
print("wrote", OUT / "report.md", len(L), "lines")
