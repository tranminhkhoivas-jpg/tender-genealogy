"""C1 cascade miner: one purchase is the public, dated signal for the next ("a new building -> furniture, lab, AV").

The signal is a TED award notice for building works (CPV 4521x), so it is public and dated by definition.
1. Sample (seed 7): TED result notices published 2023-01 .. 2024-05, 10-day slices, 3 per slice per group:
   works = a CPV 4521x (buildings) with a 45 (works) first CPV; control = no 45 CPV at all (any other award).
   One award per buyer.
2. For each buyer, TED competition notices in two windows of 24 months: BEFORE [A-24m, A) and AFTER [A+6m, A+30m].
3. For every CPV division B (2 digits): share of buyers with >= 1 call in B, before and after.
   TED grows over time (eForms), so a ratio after/before alone is not proof: lift = (after/before for works buyers)
   / (after/before for control buyers), a difference-in-differences. Cascades are found by code for every B,
   not typed by hand. Kept: B with >= 15 works buyers calling after and lift >= 1.3.
4. Open predictions: 2025-06 .. 2026-05 awards for school / health buildings (45214 / 45215) whose 6-30 month
   window is open today, listing which follow-on purchases (furniture, lab/medical, IT/AV) the buyer has called so far.
Result (2026-11-28, 155 works vs 156 control buyers): no cascade at division level (furniture 1.09, lab 0.90, IT 0.94);
the few divisions over 1.3 have 15-36 buyers each among ~40 tested, so they are not trusted. Not used in the report.
Output: evidence/c1_cascade.json, c1_cascade_cases.csv, c1_open_predictions.csv
"""
import json, random
import concurrent.futures as cf
import pandas as pd
from common import ted_search, ted_url, words, EVID

SEED, PER, TODAY = 7, 3, pd.Timestamp("2026-11-28")
F = ["publication-number", "publication-date", "buyer-name", "classification-cpv", "notice-title"]
day = lambda s: pd.Timestamp(str(s)[:10])
name = lambda p: next(iter((p.get("buyer-name") or {}).values()), [""])[0]
title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")
NAMES = {"39": "furniture", "38": "lab instruments", "33": "medical equipment / pharma", "30": "IT equipment", "32": "AV / telecom",
         "48": "software", "90": "cleaning / waste", "50": "repair & maintenance", "79": "business services",
         "71": "architecture / engineering", "45": "construction works", "09": "energy", "65": "utilities", "34": "vehicles",
         "37": "sports / music", "22": "printed matter", "35": "security", "44": "building materials", "31": "electrical",
         "42": "machinery", "15": "food", "55": "catering", "72": "IT services", "80": "education services", "85": "health services"}
rnd = random.Random(SEED)


def awards(lo_, hi_, per, cpvq, keep):
    out, seen = [], set()
    for lo in pd.date_range(lo_, hi_, freq="10D"):
        hi = lo + pd.Timedelta(days=9)
        q = f"form-type = result AND {cpvq} AND publication-date >= {lo:%Y%m%d} AND publication-date <= {hi:%Y%m%d}"
        res = [p for p in ted_search(q, F, limit=100).get("notices", []) if name(p) and keep(p.get("classification-cpv", []))]
        res = [p for p in res if name(p) not in seen]
        for p in rnd.sample(res, min(per, len(res))):
            seen.add(name(p))
            out.append({"buyer": name(p), "award": p["publication-number"], "date": day(p["publication-date"]),
                        "title": title(p), "cpv": p.get("classification-cpv", [])})
    return out


def calls(buyer, lo, hi):
    q = (f'buyer-name = "{buyer.replace(chr(34), "")}" AND form-type = competition AND '
         f"publication-date >= {lo:%Y%m%d} AND publication-date <= {hi:%Y%m%d}")
    r = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100)
    if r.get("error"):
        return None
    return [(day(p["publication-date"]), {c[:2] for c in p.get("classification-cpv", [])}, p["publication-number"], title(p))
            for p in r.get("notices", [])]


def fetch(a):
    A = a["date"]
    a["before"] = calls(a["buyer"], A - pd.DateOffset(months=24), A - pd.Timedelta(days=1))
    a["after"] = calls(a["buyer"], A + pd.DateOffset(months=6), A + pd.DateOffset(months=30))
    return a


works = awards("2023-01-01", "2024-05-31", PER, "classification-cpv = 4521*",
               lambda c: c and c[0].startswith("45") and any(x.startswith("4521") for x in c))
control = awards("2023-01-01", "2024-05-31", PER, "NOT classification-cpv = 45*",
                 lambda c: c and not any(x.startswith("45") for x in c))
with cf.ThreadPoolExecutor(4) as ex:
    works, control = list(ex.map(fetch, works)), list(ex.map(fetch, control))
ok = lambda g: [a for a in g if a["before"] is not None and a["after"] is not None]
works, control = ok(works), ok(control)
has = lambda a, w, b: any(b in c[1] for c in a[w])
share = lambda g, w, b: sum(has(a, w, b) for a in g) / len(g)
divs = sorted({d for g in (works, control) for a in g for w in ("before", "after") for c in a[w] for d in c[1]})
pairs = []
for b in divs:
    wb, wa, cb, ca = share(works, "before", b), share(works, "after", b), share(control, "before", b), share(control, "after", b)
    if wb and cb and ca:
        pairs.append({"B": b, "name": NAMES.get(b, ""), "works_buyers_calling_after": sum(has(a, "after", b) for a in works),
                      "works_before": round(wb, 3), "works_after": round(wa, 3), "control_before": round(cb, 3),
                      "control_after": round(ca, 3), "lift_dd": round((wa / wb) / (ca / cb), 2)})
pairs = sorted(pairs, key=lambda p: -p["lift_dd"])
# ponytail: no same-building (title) match: pre-2024 TED titles are "Country-City: CPV name" with no project name,
# so title overlap only matches city + CPV words (tried 2026-11-28, removed as invalid).
kept = [p for p in pairs if p["works_buyers_calling_after"] >= 15 and p["lift_dd"] >= 1.3]
cases = []
for a in works:
    for b in [p["B"] for p in kept]:
        m = sorted(c for c in a["after"] if b in c[1])
        if m:
            cases.append({"B": b, "name": NAMES.get(b, ""), "buyer": a["buyer"], "works_award": a["title"],
                          "award_date": a["date"].date(), "award_url": ted_url(a["award"]), "call": m[0][3],
                          "call_date": m[0][0].date(), "call_url": ted_url(m[0][2]), "lag_days": (m[0][0] - a["date"]).days})
cases = pd.DataFrame(cases)
cases.to_csv(EVID / "c1_cascade_cases.csv", index=False, encoding="utf-8")

# open predictions: recent school / health building awards whose follow-on window is open today
TARGET = {"39", "38", "33", "30", "32", "48"}
recent = awards("2025-06-01", "2026-05-28", 2, "classification-cpv IN (45214* 45215*)", lambda c: c and c[0].startswith("45"))


def since(a):
    a["since"] = calls(a["buyer"], a["date"] + pd.Timedelta(days=1), TODAY)
    return a


with cf.ThreadPoolExecutor(4) as ex:
    recent = [a for a in ex.map(since, recent) if a["since"] is not None]
op = pd.DataFrame([{"buyer": a["buyer"], "works_award": a["title"], "award_date": a["date"].date(), "award_url": ted_url(a["award"]),
                    "kind": "health" if any(c.startswith("45215") for c in a["cpv"]) else "education",
                    "window": f"{(a['date'] + pd.DateOffset(months=6)).date()} .. {(a['date'] + pd.DateOffset(months=30)).date()}",
                    "follow_on_seen": "; ".join(sorted({NAMES[d] for c in a["since"] for d in c[1] & TARGET}))}
                   for a in recent if a["date"] + pd.DateOffset(months=6) <= TODAY])
op.to_csv(EVID / "c1_open_predictions.csv", index=False, encoding="utf-8")
out = {"rule": "C1 cascade: building-works award (CPV 4521x) -> same buyer calls in CPV division B in months 6-30, "
               "vs the 24 months before, vs control awards (difference-in-differences)",
       "works_buyers": len(works), "control_buyers": len(control),
       "pairs_kept": kept,
       "median_lag_days": {p["B"]: float(cases[cases.B == p["B"]].lag_days.median()) for p in kept} if len(cases) else {},
       "open_windows": len(op), "open_without_follow_on_yet": int((op.follow_on_seen == "").sum()) if len(op) else 0,
       "all_pairs": pairs}
(EVID / "c1_cascade.json").write_text(json.dumps(out, indent=1, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in out.items() if k != "all_pairs"}, default=str))
