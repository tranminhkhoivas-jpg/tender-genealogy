"""R2 live check: for radar windows that are open now, has the predicted call already appeared on TED?

Forward test of today's radar: each prediction was made from an award notice published earlier; here TED
is asked for competition notices of the same buyer (same name or same buyer identifier, see buyer_q) published from window_open to TODAY.
Hit = shared 4-digit CPV class (as in r2b_backtest.py), published after the award notice itself; tight = the call title also shares >= 2 words
with the old contract title. Windows run until window_close, so the hit rate can only grow.
Output: evidence/r2c_live_check.json, evidence/r2c_live_check_cases.csv
"""
import json
import pandas as pd
from common import ted_search, ted_url, words, buyer_q, EVID

TODAY = pd.Timestamp("2026-11-28")
r = pd.read_csv(EVID / "r2_radar.csv")
r = r[r.status == "open now"].copy()
GW = EVID / "title_generic_words.json"  # filler words from m14_failed_backtest.py; same object-word rule as M14
GENERIC = set(json.loads(GW.read_text(encoding="utf-8"))) if GW.exists() else set()
core = lambda t: words(str(t).split(" – ")[-1]) - GENERIC
title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")
import random
rows, fetched = [], []
for x in r.itertuples():
    lo = pd.Timestamp(x.window_open)
    q = (f'({buyer_q(x.buyer_name, x.url)}) AND form-type = competition AND '
         f"publication-date >= {lo:%Y%m%d} AND publication-date <= {TODAY:%Y%m%d}")
    res = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100)
    cpv4 = str(x.cpv)[:4]
    tw = core(x.lot_title if isinstance(x.lot_title, str) else x.title) - words(str(x.buyer_name))
    award_day = str(x.published_at)[:10]  # a call on or before the award's own publication is that procedure, not the next one
    m = [p for p in res.get("notices", []) if cpv4 in {c[:4] for c in p.get("classification-cpv", [])}
         and p["publication-date"][:10] > award_day]
    t = [p for p in m if len((core(title(p)) - words(str(x.buyer_name))) & tw) >= 2]
    best = max(m, key=lambda p: len((core(title(p)) - words(str(x.buyer_name))) & tw)) if m else None  # show the call closest to the old contract
    fetched.append((res.get("notices", []), award_day, cpv4, tw))
    rows.append({"buyer": x.buyer_name, "country": x.country, "contract": x.lot_title if isinstance(x.lot_title, str) else x.title,
                 "contract_end": x.contract_end, "window_open": x.window_open, "award_url": x.url,
                 "ted_error": res.get("error"), "buyer_on_ted": bool(res.get("notices")), "hit": bool(m), "hit_tight": bool(t),
                 "call": title(best) if best else "", "call_date": best["publication-date"][:10] if best else "",
                 "call_url": ted_url(best["publication-number"]) if best else "",
                 "first_call_date": min(p["publication-date"][:10] for p in m) if m else ""})  # ledger.py replays as of an earlier date
# placebo (as in r2b): same fetched buyer notices, checked against ANOTHER open window's CPV4 and title words
sh = [(f[2], f[3]) for f in fetched]; random.Random(7).shuffle(sh)
for row, (ns, ad, _c, _), (pc, pw) in zip(rows, fetched, sh):
    pm = [p for p in ns if pc in {c[:4] for c in p.get("classification-cpv", [])} and p["publication-date"][:10] > ad]
    row["placebo_first_date"] = min(p["publication-date"][:10] for p in pm) if pm else ""
    row["placebo"], row["placebo_tight"] = bool(pm), any(len((core(title(p)) - words(str(row["buyer"]))) & pw) >= 2 for p in pm)
    # robustness (as r2b): a division-level class (e.g. 3300 = all medical products) never counts
    row["hit_specific"], row["placebo_specific"] = row["hit"] and not _c.endswith("00"), bool(pm) and not pc.endswith("00")
df = pd.DataFrame(rows)
df.to_csv(EVID / "r2c_live_check_cases.csv", index=False, encoding="utf-8")
ok = df[df.ted_error.isna()]
out = {"rule": "R2 live: open window -> same buyer competition with shared CPV4 on TED since window_open (as of TODAY)",
       "today": str(TODAY.date()), "open_windows": len(df), "ted_errors": int(df.ted_error.notna().sum()),
       "buyers_found_on_ted": int(ok.buyer_on_ted.sum()), "hits": int(ok.hit.sum()), "hits_tight": int(ok.hit_tight.sum()),
       "hit_share_of_buyers_on_ted": round(ok[ok.buyer_on_ted].hit.mean(), 3) if ok.buyer_on_ted.any() else None,
       "hit_share_all": round(ok.hit.mean(), 3), "placebo_share_all": round(ok.placebo.mean(), 3),
       "specific_class_share_all": round(ok.hit_specific.mean(), 3), "placebo_specific_class_share_all": round(ok.placebo_specific.mean(), 3),
       "tight_share_all": round(ok.hit_tight.mean(), 3), "placebo_tight_share_all": round(ok.placebo_tight.mean(), 3),
       "median_days_window_open": int((TODAY - pd.to_datetime(ok.window_open)).dt.days.median())}
# subsets behind the R2 play (atenos flaw-suspicion r2-play-not-backtested-by-subset): flags from the radar row of the same award
fl = ok.merge(r.drop_duplicates("url")[["url", "single_bid", "renewable"]], left_on="award_url", right_on="url", how="left")
out["by_subset"] = {f"{k}_{v}".lower(): {"n": len(g), "hit_share": round(g.hit.mean(), 3), "placebo_share": round(g.placebo.mean(), 3)}
                    for k in ("single_bid", "renewable") for v, g in fl.groupby(k)}
for v, g in fl.groupby("single_bid"):  # exposure: a window open longer has had more time to get its call (atenos flaw-suspicion single-bid-exposure-time)
    out["by_subset"][f"single_bid_{v}".lower()]["median_days_open"] = int((TODAY - pd.to_datetime(g.window_open)).dt.days.median())
# country mix check: in countries with 8+ windows and both kinds, is the single-bid share lower?
cs = fl.groupby(["country", "single_bid"]).hit.agg(["size", "mean"]).unstack()
cs = cs[(cs["size"].fillna(0).sum(axis=1) >= 8) & cs["size"].notna().all(axis=1)]
out["single_bid_by_country"] = {"countries": len(cs), "single_bid_lower": int((cs["mean"][True] < cs["mean"][False]).sum()),
                                "tied": int((cs["mean"][True] == cs["mean"][False]).sum())}
(EVID / "r2c_live_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
