"""R2 backtest on TED: did contracts that already ended get re-tendered in the R2 window?

The dataset has only ~10 recurring contracts that already ended (its notices are mostly 2026), so the
test uses TED's full history (keyless API), like r1b:
1. Sample: TED result (award) notices whose lot contract end E falls 2025-03 .. 2026-05 and that ran
   12+ months (start <= E - 365 days). 10-day slices of E, up to 7 random notices per slice (seed 7).
2. For each, TED is asked for competition notices of the same buyer (same name or buyer identifier, common.buyer_q) published in [E-12m, E].
   Hit (strict) = a call sharing a 4-digit CPV class published in [E-12m, E-3m] (the R2 rule);
   hit (loose) = the same in [E-12m, E] (late calls count);
   hit (tight) = strict hit whose own title (TED's "country - CPV name - title" prefix removed) shares >= 2 words
   with the old contract's title: the same object bought again, not just another purchase in that class (words of the
   buyer's name and generic filler words from evidence/title_generic_words.json do not count, as in m14).
3. Placebo base rate: the same check against the CPV classes of ANOTHER sampled contract (shuffled),
   on the same buyer results. It measures "this buyer published some call then"; lift = hit / placebo.
Output: evidence/r2b_backtest.json, evidence/r2b_backtest_cases.csv
"""
import json, random
import pandas as pd
from common import ted_search, ted_url, words, buyer_q, EVID

SEED, PER_SLICE = 7, 7
F = ["publication-number", "publication-date", "buyer-name", "classification-cpv",
     "contract-duration-end-date-lot", "contract-duration-start-date-lot", "notice-title"]
day = lambda s: pd.Timestamp(str(s)[:10])
name = lambda p: next(iter((p.get("buyer-name") or {}).values()), [""])[0]
title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")
GW = EVID / "title_generic_words.json"  # filler words from m14_failed_backtest.py; same object-word rule as M14
GENERIC = set(json.loads(GW.read_text(encoding="utf-8"))) if GW.exists() else set()
core = lambda t: words(str(t).split(" – ")[-1]) - GENERIC  # TED titles: "country – CPV name – own title"
rnd = random.Random(SEED)
sample = []
for lo in pd.date_range("2025-03-01", "2026-05-31", freq="10D"):
    hi = lo + pd.Timedelta(days=9)
    q = (f"form-type = result AND contract-duration-end-date-lot >= {lo:%Y%m%d} AND "
         f"contract-duration-end-date-lot <= {hi:%Y%m%d} AND "
         f"contract-duration-start-date-lot <= {hi - pd.Timedelta(days=365):%Y%m%d}")
    res = ted_search(q, F, limit=100).get("notices", [])
    res = [p for p in res if name(p)]
    for p in rnd.sample(res, min(PER_SLICE, len(res))):
        ends = [day(e) for e in p.get("contract-duration-end-date-lot", []) if lo <= day(e) <= hi]
        if ends:
            sample.append({"award": p["publication-number"], "buyer": name(p), "title": title(p),
                           "end": min(ends), "cpv4": {c[:4] for c in p.get("classification-cpv", [])}})
rows = []
for s in sample:
    lo, end = s["end"] - pd.DateOffset(months=12), s["end"]
    q = (f'({buyer_q(s["buyer"], s["award"])}) AND form-type = competition AND '
         f"publication-date >= {lo:%Y%m%d} AND publication-date <= {end:%Y%m%d}")
    res = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100)
    s["calls"] = [(day(p["publication-date"]), {c[:4] for c in p.get("classification-cpv", [])}, p["publication-number"], title(p))
                  for p in res.get("notices", [])]
    s["error"] = res.get("error")
ok = [s for s in sample if not s["error"]]
shuf = [(s["cpv4"], core(s["title"]) - words(s["buyer"])) for s in ok]; rnd.shuffle(shuf)




def check(s, cpv, tw):
    m = [c for c in s["calls"] if c[1] & cpv]
    strict = [c for c in m if c[0] <= s["end"] - pd.DateOffset(months=3)]
    tight = [c for c in strict if len((core(c[3]) - words(s["buyer"])) & tw) >= 2]
    return m, strict, tight


for s, (pc, pw) in zip(ok, shuf):
    m, st, ti = check(s, s["cpv4"], core(s["title"]) - words(s["buyer"])); pm, pst, pti = check(s, pc, pw)
    first = min(ti or m, key=lambda c: c[0]) if m else None
    rows.append({"buyer": s["buyer"], "old_contract": s["title"], "contract_end": s["end"].date(),
                 "award_url": ted_url(s["award"]), "buyer_calls_in_window": len(s["calls"]),
                 "hit_loose": bool(m), "hit_strict": bool(st), "hit_tight": bool(ti),
                 "placebo_loose": bool(pm), "placebo_strict": bool(pst), "placebo_tight": bool(pti),
                 "new_call": first[3] if first else "", "call_date": first[0].date() if first else "",
                 "call_url": ted_url(first[2]) if first else "",
                 "lead_days_before_end": (s["end"] - first[0]).days if first else None,
                 # robustness: drop division-level classes (e.g. 3300 = all medical products), which match unrelated objects
                 "hit_strict_specific": bool(check(s, {c for c in s["cpv4"] if not c.endswith("00")}, set())[1]),
                 "placebo_strict_specific": bool(check(s, {c for c in pc if not c.endswith("00")}, set())[1])})
df = pd.DataFrame(rows)
def _single_bid(u):  # fewest tenders received over the award's lots == 1 (same rule as r2_expiry_radar); None if not stated
    import re
    m = re.search(r"(\d+-\d{4})", str(u))
    x = (ted_search(f"publication-number = {m.group(1)}", ["publication-number", "received-submissions-type-code", "received-submissions-type-val"], limit=1).get("notices") or [{}])[0] if m else {}
    t = [int(v) for c, v in zip(x.get("received-submissions-type-code") or [], x.get("received-submissions-type-val") or []) if c == "tenders" and str(v).isdigit()]
    return (min(t) == 1) if t else None
df["single_bid"] = df.award_url.map(_single_bid)  # subset behind the R2 play (atenos flaw-suspicion r2-play-not-backtested-by-subset)
df.to_csv(EVID / "r2b_backtest_cases.csv", index=False, encoding="utf-8")
r = lambda c: round(df[c].mean(), 3)
out = {"rule": "R2 backtest on TED: ended 12m+ contract (end 2025-03..2026-05) -> same buyer competition with shared CPV4 in [E-12m, E-3m] (strict) / [E-12m, E] (loose)",
       "contracts_tested": len(df), "ted_errors": len(sample) - len(ok),
       "hit_strict": r("hit_strict"), "hit_loose": r("hit_loose"),
       "placebo_strict": r("placebo_strict"), "placebo_loose": r("placebo_loose"),
       "hit_tight": r("hit_tight"), "placebo_tight": r("placebo_tight"),
       "median_lead_days_before_end": float(df.lead_days_before_end.median()) if df.hit_loose.any() else None}
out["lift_strict"] = round(out["hit_strict"] / out["placebo_strict"], 1) if out["placebo_strict"] else None
# robustness: big buyers publish many calls (TED answers capped at 100), so split by buyer activity
size = pd.cut(df.buyer_calls_in_window, [-1, 19, 99, 10**6], labels=["under 20 calls", "20-99 calls", "100+ calls (capped)"])
out["by_buyer_activity"] = {str(k): {"n": int(len(g)), "hit_strict": round(g.hit_strict.mean(), 3), "placebo_strict": round(g.placebo_strict.mean(), 3)}
                            for k, g in df.groupby(size, observed=True)}
out["strict_specific_class"] = {"hit": r("hit_strict_specific"), "placebo": r("placebo_strict_specific"),
                                 "note": "same rule, CPV4 classes ending in 00 (division level) ignored on both sides"}
out["lift_tight"] = round(out["hit_tight"] / out["placebo_tight"], 1) if out["placebo_tight"] else None
out["by_single_bid"] = {str(k).lower(): {"n": int(len(g)), "hit_strict": round(g.hit_strict.mean(), 3), "placebo_strict": round(g.placebo_strict.mean(), 3)}
                        for k, g in df[df.single_bid.notna()].groupby("single_bid")}
(EVID / "r2b_backtest.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
