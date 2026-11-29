"""M14 backtest on TED: a rule card the miner found by itself ("earlier tender failed or cancelled", 4 tenders,
median lead 89 days) tested on TED's full history, keyless, like r2b_backtest.py.

1. Sample: TED result notices published 2025-01 .. 2025-12 where no lot got a winner (winner-selection-status
   only clos-nw / open-nw). 10-day slices, up to 7 random per slice (seed 7).
   Control group: the same number of result notices from the same slices WITH a winner (selec-w).
2. For each, TED is asked for competition notices of the same buyer published in (P, P + 180 days].
   Hit = shares a 4-digit CPV class; tight = also shares >= 2 title words (TED title prefix removed, and words of the
   buyer's own name dropped: titles often carry the hospital's name, which would match every call of that buyer).
   A call of the SAME procedure (same procedure-identifier, e.g. a notice for remaining lots) is not a relaunch: excluded.
   Generic title words (in the call titles of >= 1% of sampled buyers, at least 5: "supply", "suministro", "para",
   "zajištění" ...) are dropped too, so two shared filler words do not count as the same object; the list is saved to
   evidence/title_generic_words.json and reused by supplier_brief.py.
3. Placebo: the same buyer calls checked against ANOTHER sampled notice's CPV classes and title words, taken from a
   notice of the SAME country where possible (same language, so filler words cannot inflate the real hit only).
The question: does a failed tender predict a re-tender of the same thing, more than a successful one and more than chance?
Output: evidence/m14_failed_backtest.json, evidence/m14_failed_backtest_cases.csv
"""
import json, random
import pandas as pd
from common import ted_search, ted_url, words, EVID

SEED, PER_SLICE, DAYS = 7, 7, 180
F = ["publication-number", "publication-date", "buyer-name", "classification-cpv", "notice-title", "winner-selection-status", "procedure-identifier", "buyer-country"]
day = lambda s: pd.Timestamp(str(s)[:10])
name = lambda p: next(iter((p.get("buyer-name") or {}).values()), [""])[0]
title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")
pids = lambda p: {p["procedure-identifier"]} if isinstance(p.get("procedure-identifier"), str) else set(p.get("procedure-identifier") or [])
core = lambda t: words(str(t).split(" – ")[-1])
rnd = random.Random(SEED)
sample = []
for lo in pd.date_range("2025-01-01", "2025-12-31", freq="10D"):
    hi = lo + pd.Timedelta(days=9)
    for group, st in [("failed", "(clos-nw, open-nw)"), ("awarded", "(selec-w)")]:
        q = f"form-type = result AND winner-selection-status IN {st} AND publication-date >= {lo:%Y%m%d} AND publication-date <= {hi:%Y%m%d}"
        res = [p for p in ted_search(q, F, limit=100).get("notices", []) if name(p)]
        if group == "failed":  # every lot without a winner: the whole procedure failed
            res = [p for p in res if "selec-w" not in p.get("winner-selection-status", [])]
        for p in rnd.sample(res, min(PER_SLICE, len(res))):
            sample.append({"group": group, "notice": p["publication-number"], "buyer": name(p), "title": title(p),
                           "pub": day(p["publication-date"]), "proc": pids(p), "cc": ",".join(p.get("buyer-country") or []), "cpv4": {c[:4] for c in p.get("classification-cpv", [])}})
for s in sample:
    q = (f'buyer-name = "{s["buyer"].replace(chr(34), "")}" AND form-type = competition AND '
         f"publication-date > {s['pub']:%Y%m%d} AND publication-date <= {s['pub'] + pd.Timedelta(days=DAYS):%Y%m%d}")
    res = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title", "procedure-identifier"], limit=100)
    s["calls"] = [(day(p["publication-date"]), {c[:4] for c in p.get("classification-cpv", [])}, p["publication-number"], title(p))
                  for p in res.get("notices", []) if not s["proc"] & pids(p)]
    s["error"] = res.get("error")
ok = [s for s in sample if not s["error"]]
from collections import Counter
dfb = Counter(w for s in ok for w in set().union(*[core(c[3]) for c in s["calls"]] or [set()]))
GENERIC = {w for w, n in dfb.items() if n >= max(5, 0.01 * len(ok))}
(EVID / "title_generic_words.json").write_text(json.dumps(sorted(GENERIC), ensure_ascii=False), encoding="utf-8")
obj = lambda t, s: core(t) - words(s["buyer"]) - GENERIC  # object words: no buyer name, no filler
check = lambda s, cpv, tw: ([c for c in s["calls"] if c[1] & cpv],
                           [c for c in s["calls"] if c[1] & cpv and len(obj(c[3], s) & tw) >= 2])
rows = []
for g in ["failed", "awarded"]:
    grp = [s for s in ok if s["group"] == g]
    def other(i):  # placebo donor: another notice of the same country (rotate), else any other notice
        same = [j for j, x in enumerate(grp) if x["cc"] == grp[i]["cc"]]
        j = same[(same.index(i) + 1) % len(same)] if len(same) > 1 else rnd.choice([j for j in range(len(grp)) if j != i])
        return grp[j]["cpv4"], obj(grp[j]["title"], grp[j])
    for i, s in enumerate(grp):
        (pc, pw) = other(i)
        m, t = check(s, s["cpv4"], obj(s["title"], s)); pm, pt = check(s, pc, pw)
        first = min(t or m, key=lambda c: c[0]) if m else None
        rows.append({"group": g, "buyer": s["buyer"], "old_title": s["title"], "result_date": s["pub"].date(),
                     "result_url": ted_url(s["notice"]), "buyer_calls_180d": len(s["calls"]),
                     "hit": bool(m), "hit_tight": bool(t), "placebo": bool(pm), "placebo_tight": bool(pt),
                     "new_call": first[3] if first else "", "call_date": first[0].date() if first else "",
                     "call_url": ted_url(first[2]) if first else "", "lead_days": (first[0] - s["pub"]).days if first else None})
df = pd.DataFrame(rows)
df.to_csv(EVID / "m14_failed_backtest_cases.csv", index=False, encoding="utf-8")
out = {"generic_words": len(GENERIC), "rule": f"M14 backtest on TED: result notice with no winner (2025) -> same buyer competition, shared CPV4, within {DAYS} days",
       "ted_errors": len(sample) - len(ok)}
for g, d in df.groupby("group"):
    tl = d[d.hit_tight].lead_days
    out[g] = {"n": len(d), "hit": round(d.hit.mean(), 3), "placebo": round(d.placebo.mean(), 3),
              "hit_tight": round(d.hit_tight.mean(), 3), "placebo_tight": round(d.placebo_tight.mean(), 3),
              # robustness: first same-object call 14+ days later (drops quick relaunches of the same procedure)
              "hit_tight_14d_plus": round((d.hit_tight & (d.lead_days >= 14)).mean(), 3),
              "median_lead_days_tight": float(tl.median()) if len(tl) else None}
(EVID / "m14_failed_backtest.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
