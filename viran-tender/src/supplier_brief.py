"""Supplier brief: one supplier's watchlist from the evidence files (supplier-use bonus).

Input: CPV prefixes (e.g. 72 or 4800) and country codes. Output out/supplier_<cpv>_<cc>.md with
 1. R2 re-tender windows open now / upcoming in those CPVs and countries (who, when, incumbent, single bid);
 2. which trigger types (miner cards) came before past tenders in those CPVs, with typical lead and where
    an outsider can watch for them;
 3. dated example triggers for those CPVs (quote + tender link) to show the pattern is real;
 4. failed-tender radar (miner card M14, tested on TED): procedures in those CPVs that ended with NO winner in the
    last 60 days, and whether the buyer has relaunched yet (TED, keyless, cached in cache/).
No LLM call. Sections 1-3 read evidence/ and the HF parquet; section 4 asks TED (answers cached on disk).
Usage: python supplier_brief.py 72,48 FI,SE   (country list optional; "all" = every country)
"""
import json, sys
import pandas as pd
from common import db, ted_search, ted_url, words, EVID, ROOT


def link(text, url):  # same as report.link (report.py runs on import, so not imported)
    text = str(text).replace("|", "/")[:90]
    return f"[{text}]({url})" if isinstance(url, str) and url.startswith("http") else text


OUT = ROOT / "out"; OUT.mkdir(exist_ok=True)


def match(cpv, prefixes):
    s = cpv.fillna("").astype(str).str.replace(r"\D", "", regex=True)
    return s.apply(lambda c: any(c.startswith(p) for p in prefixes))


TODAY = pd.Timestamp("2026-11-28")  # fixed so cached TED answers are reused
ISO3 = {"AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK", "EE": "EST", "ES": "ESP",
        "FI": "FIN", "FR": "FRA", "GR": "GRC", "HR": "HRV", "HU": "HUN", "IE": "IRL", "IT": "ITA", "LT": "LTU", "LU": "LUX",
        "LV": "LVA", "MT": "MLT", "NL": "NLD", "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK",
        "NO": "NOR", "IS": "ISL", "LI": "LIE", "CH": "CHE"}


pids = lambda p: {p["procedure-identifier"]} if isinstance(p.get("procedure-identifier"), str) else set(p.get("procedure-identifier") or [])


def failed_radar(cpvs, ccs):
    """M14 forward: no-winner results in the last 60 days in these CPVs; relaunched yet by the same buyer?"""
    name = lambda p: next(iter((p.get("buyer-name") or {}).values()), [""])[0]
    title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")
    gw = EVID / "title_generic_words.json"  # filler words, written by m14_failed_backtest.py (shipped in evidence/)
    generic = set(json.loads(gw.read_text(encoding="utf-8"))) if gw.exists() else set()
    core = lambda t: words(str(t).split(" – ")[-1]) - generic
    cpvq = " OR ".join(f"classification-cpv = {c}*" for c in cpvs)
    ccq = f" AND buyer-country IN ({', '.join(ISO3[c] for c in ccs if c in ISO3)})" if ccs else ""
    q = (f"form-type = result AND winner-selection-status IN (clos-nw, open-nw) AND NOT winner-selection-status = selec-w "
         f"AND ({cpvq}){ccq} AND publication-date >= {TODAY - pd.Timedelta(days=60):%Y%m%d} AND publication-date <= {TODAY:%Y%m%d} SORT BY publication-date DESC")
    res = ted_search(q, ["publication-number", "publication-date", "buyer-name", "buyer-country", "classification-cpv", "notice-title",
                         "procedure-identifier"], limit=100)
    rows, seen = [], set()
    for p in [p for p in res.get("notices", []) if name(p)]:
        proc = pids(p)
        if proc & seen:  # one procedure can publish several result notices: count it once
            continue
        seen |= proc
        d, c4, tw = p["publication-date"][:10], {c[:4] for c in p.get("classification-cpv", [])}, core(title(p)) - words(name(p))
        qq = (f'buyer-name = "{name(p).replace(chr(34), "")}" AND form-type = competition AND '
              f"publication-date > {d.replace('-', '')} AND publication-date <= {TODAY:%Y%m%d}")
        calls = ted_search(qq, ["publication-number", "publication-date", "classification-cpv", "notice-title", "procedure-identifier"],
                           limit=100).get("notices", [])
        # same procedure-identifier = a notice of the failed procedure itself (e.g. remaining lots), not a relaunch;
        # buyer-name words dropped from titles (a hospital name in both titles is not the same object)
        hit = [x for x in calls if c4 & {c[:4] for c in x.get("classification-cpv", [])} and not proc & pids(x)
               and len((core(title(x)) - words(name(p))) & tw) >= 2]
        rows.append({"date": d, "buyer": name(p), "country": ",".join(p.get("buyer-country", [])), "title": title(p),
                     "url": ted_url(p["publication-number"]),
                     "relaunch": f"{min(hit, key=lambda x: x['publication-date'])['publication-date'][:10]}: "
                                 f"[TED]({ted_url(min(hit, key=lambda x: x['publication-date'])['publication-number'])})" if hit else ""})
    return pd.DataFrame(rows), res.get("totalNoticeCount", len(rows))


def main(cpvs, ccs):
    radar = pd.read_csv(EVID / "r2_radar.csv")
    live = EVID / "r2c_live_check_cases.csv"  # open windows already checked on TED (r2c_live_check.py)
    live = pd.read_csv(live).query("hit").drop_duplicates("award_url").set_index("award_url") if live.exists() else pd.DataFrame()
    out_now = lambda u: (f"call out {live.loc[u, 'call_date']}: [{str(live.loc[u, 'call']).split(' – ')[-1][:50]}]({live.loc[u, 'call_url']})"
                         f"{' (same title words)' if live.loc[u, 'hit_tight'] else ' (same CPV class only)'}" if u in live.index else "")
    typed = pd.read_csv(EVID / "miner_triggers_typed.csv")
    cards = pd.read_csv(EVID / "rule_cards.csv").set_index("label")
    tcpv = db().sql("select tender_id::varchar tender_id, any_value(cpv_codes[1]) cpv from n group by 1").df()
    typed = typed.merge(tcpv, on="tender_id", how="left")
    typed = typed[match(typed.cpv, cpvs) & typed.type.isin(cards.index)
                  & typed.lead_days.between(30, 3649)]
    r = radar[match(radar.cpv, cpvs)]
    if ccs:
        r, typed_cc = r[r.country.isin(ccs)], typed[typed.country.isin(ccs)]
    else:
        typed_cc = typed
    tag = f"{'-'.join(cpvs)}_{'-'.join(ccs) or 'all'}"
    L = [f"# Supplier brief: CPV {', '.join(cpvs)} in {', '.join(ccs) or 'all countries'}", "",
         "Built from the Viran dataset by `src/supplier_brief.py`. Every row links to its notice.", "",
         f"## 1. Re-tenders to prepare for ({len(r)} contracts, {int((r.status == 'open now').sum())} windows open now)", "",
         "Window = contract end minus 12 to 3 months, when the buyer usually publishes the new call. \"live on TED\" = the buyer already published a call in the same CPV class since the window opened (checked 2026-11-28).", "",
         "| status | window | buyer | contract | incumbent | bids | end | live on TED |", "|---|---|---|---|---|---|---|---|"]
    for x in r.head(30).itertuples():
        L.append(f"| {x.status} | {x.window_open} to {x.window_close} | {x.buyer_name} ({x.country}) | "
                 f"{link(x.lot_title if isinstance(x.lot_title, str) else x.title, x.url)} | {x.incumbent} | "
                 f"{'' if pd.isna(x.bids) else int(x.bids)}{' (single bid)' if x.single_bid else ''} | {x.contract_end} | {out_now(x.url)} |")
    # signals: use country-filtered rows if any, else all countries for this CPV (say so)
    sig, scope = (typed_cc, "these countries") if len(typed_cc) else (typed, "all countries (none in yours)")
    g = sig.groupby("type").agg(tenders=("tender_id", "nunique"), lead=("lead_days", "median")).sort_values("tenders", ascending=False)
    L += ["", f"## 2. Signals that came before tenders in these CPVs ({scope})", "",
          "| signal (rule card) | past tenders | median lead (days) | where to watch |", "|---|---|---|---|"]
    for t, x in g.iterrows():
        c = cards.loc[t]
        L.append(f"| {c.card_id} {t} | {int(x.tenders)} | {int(x.lead)} | {str(c.where_public)[:140]} |")
    L += ["", "## 3. Dated examples", ""]
    for x in sig.sort_values("confidence", ascending=False).drop_duplicates("tender_id").head(8).itertuples():
        L.append(f"- {x.event_date}: \"{str(x.quote)[:160]}\" -> {link(x.tender_title, x.tender_url)} "
                 f"({x.buyer}, {x.country}, tender {x.tender_date}, lead {int(x.lead_days)} days)")
    if not len(sig):
        L.append("- none in the dataset for these CPVs")
    fr, total = failed_radar(cpvs, ccs)
    m14 = json.loads((EVID / "m14_failed_backtest.json").read_text(encoding="utf-8"))
    waiting = fr[fr.relaunch == ""] if len(fr) else fr
    L += ["", f"## 4. Failed tenders: watch for the relaunch ({total} result notices in the last 60 days; newest {len(fr)} procedures checked, {len(waiting)} not relaunched yet)", "",
          "Procedures in these CPVs that ended with no winner (TED result notices, winner-selection-status clos-nw / open-nw, no lot awarded). The date is when TED published the result notice; the procedure may have failed some days before, "
          "so a buyer can relaunch the same week. A notice of the same procedure (same procedure-identifier) does not count as a relaunch. "
          f"On TED history {m14['failed']['hit_tight']:.0%} of such procedures were followed by the same buyer's call for the same object within 180 days "
          f"(vs {m14['awarded']['hit_tight']:.0%} after a successful award, {m14['failed']['placebo_tight']:.0%} placebo; "
          "`evidence/m14_failed_backtest.json`). \"relaunched\" = that call is already out (same 4-digit CPV class and 2+ object words in the title; buyer-name words and common filler words such as \"supply\" or \"para\" do not count).", "",
          "| no-winner result published | buyer | procedure | relaunched |", "|---|---|---|---|"]
    for x in (fr.sort_values(["relaunch", "date"], ascending=[False, False]).head(25).itertuples() if len(fr) else []):
        L.append(f"| {x.date} | {x.buyer} ({x.country}) | {link(x.title.split(' – ')[-1], x.url)} | {x.relaunch or 'not yet'} |")
    p = OUT / f"supplier_{tag}.md"
    p.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"wrote {p.name}: radar={len(r)} open={int((r.status == 'open now').sum())} signal_types={len(g)} examples={min(8, sig.tender_id.nunique())} failed={len(fr)} waiting={len(waiting)}")


if __name__ == "__main__":
    cp = sys.argv[1].split(",") if len(sys.argv) > 1 else ["33"]
    cc = [] if len(sys.argv) < 3 or sys.argv[2] == "all" else sys.argv[2].upper().split(",")
    main(cp, cc)
