"""G1 genealogy: for what share of tenders was there a public ancestor, and since when? (senior review 4: recall)

Every other test here measures precision (when a signal fires, does a tender follow). This one starts from the tenders.
Sample: the same 300 random 2026 TED calls as r1b_pin_rate_ted.py (seed 7). For each call, TED is asked once for the
same buyer's result notices (common.buyer_q: name OR buyer identifier) published before the call that either came in
the 180 days before it or have a lot contract ending 3-12 months after it. Ancestors:
- PIN: tight PIN from r1b (same CPV class + 2 title words, 18 months before).
- expiring contract (R2): a result notice of the buyer, shared 4-digit CPV class, lot contract ending in
  [call + 3 months, call + 12 months], ran 12+ months: the call sits in that contract's R2 window. Public since the
  award notice's publication. Tight = its title also shares 2+ object words with the call (as M14 / r2b).
- failed tender (M14): a no-winner result (clos-nw / open-nw, no selec-w) of the buyer in the 180 days before, shared
  CPV class and 2+ object words, another procedure.
Placebo: the same fetched notices checked against ANOTHER call's CPV classes and object words (shuffled, seed 7).
Lead = call date - earliest signal date (PIN date; failed tender result date; for an expiring contract the R2 window opening,
end - 12 months, or its award date if later).
CLI: `python src/g1_genealogy.py <TED publication number>` prints the family tree of one call (any 2026 TED call).
Output (sample run): evidence/g1_coverage.json, evidence/g1_cases.csv
"""
import json, random, sys
import pandas as pd
from common import ted_search, ted_url, words, buyer_q, EVID

GW = EVID / "title_generic_words.json"
GENERIC = set(json.loads(GW.read_text(encoding="utf-8"))) if GW.exists() else set()
day = lambda s: pd.Timestamp(str(s)[:10])
title = lambda p: (p.get("notice-title") or {}).get("eng") or next(iter((p.get("notice-title") or {}).values()), "")
name = lambda p: next(iter((p.get("buyer-name") or {}).values()), [""])[0]
pids = lambda p: {p["procedure-identifier"]} if isinstance(p.get("procedure-identifier"), str) else set(p.get("procedure-identifier") or [])
F = ["publication-number", "publication-date", "classification-cpv", "notice-title", "winner-selection-status", "procedure-identifier",
     "contract-duration-end-date-lot", "contract-duration-start-date-lot"]


def call_meta(pub):
    r = ted_search(f"publication-number = {pub}", ["publication-number", "publication-date", "buyer-name", "classification-cpv",
                                                     "notice-title", "procedure-identifier"], limit=1).get("notices") or []
    return r[0] if r else None


def fetch(pub):
    """The call and its buyer's result notices that can be ancestors (one TED query)."""
    c = call_meta(pub)
    if not c:
        return None, []
    d = day(c["publication-date"])
    lo, e1, e2 = d - pd.Timedelta(days=180), d + pd.DateOffset(months=3), d + pd.DateOffset(months=12)
    q = (f"({buyer_q(name(c), pub)}) AND form-type = result AND publication-date < {d:%Y%m%d} AND "
         f"(publication-date >= {lo:%Y%m%d} OR (contract-duration-end-date-lot >= {e1:%Y%m%d} AND "
         f"contract-duration-end-date-lot <= {e2:%Y%m%d}))")
    r = ted_search(q, F, limit=100)
    return c, (None if r.get("error") else r.get("notices", []))


def obj(t, buyer):
    return words(str(t).split(" – ")[-1]) - GENERIC - words(buyer)


def ancestors(c, res, cpv4, ow):
    """Expiring-contract and failed-tender ancestors of call c among res, judged on CPV classes cpv4 and object words ow."""
    d, out = day(c["publication-date"]), []
    e1, e2 = d + pd.DateOffset(months=3), d + pd.DateOffset(months=12)
    for p in res or []:
        if not (cpv4 & {x[:4] for x in p.get("classification-cpv", [])}) or (pids(p) & pids(c)):
            continue
        shared = len(obj(title(p), name(c)) & ow)
        ends = [day(x) for x in p.get("contract-duration-end-date-lot", []) if e1 <= day(x) <= e2]
        starts = [day(x) for x in p.get("contract-duration-start-date-lot", [])]
        if ends and (not starts or min(ends) - min(starts) >= pd.Timedelta(days=365)):
            # signal date = when the R2 window opens (end - 12 months), not the award date: the award only says the contract exists
            out.append({"type": "expiring contract", "tight": shared >= 2,
                        "date": max(day(p["publication-date"]), min(ends) - pd.DateOffset(months=12)), "award": day(p["publication-date"]),
                        "detail": f"awarded {day(p['publication-date']).date()}, contract ends {min(ends).date()}", "title": title(p), "url": ted_url(p["publication-number"])})
        st = set(p.get("winner-selection-status") or [])
        if st & {"clos-nw", "open-nw"} and "selec-w" not in st and d - day(p["publication-date"]) <= pd.Timedelta(days=180) and shared >= 2:
            out.append({"type": "failed tender", "tight": True, "date": day(p["publication-date"]), "detail": "ended with no winner",
                        "title": title(p), "url": ted_url(p["publication-number"])})
    return out


def tree(pub):
    c, res = fetch(pub)
    if not c:
        return print(f"{pub}: not found on TED")
    cpv4 = {x[:4] for x in c.get("classification-cpv", [])}
    a = sorted(ancestors(c, res, cpv4, obj(title(c), name(c))), key=lambda x: (not x["tight"], x["date"], -len(obj(x["title"], name(c)) & obj(title(c), name(c)))))  # ties: closest title first
    a = list({(x["type"], x["title"]): x for x in reversed(a)}.values())[::-1]  # one line per contract title, first kept
    d = day(c["publication-date"])
    print(f"{title(c)}\n  buyer: {name(c)}\n  call published {d.date()}  {ted_url(pub)}")
    for x in a[:8]:
        print(f"  <- {x['date'].date()} ({(d - x['date']).days} days before) {x['type']}{' (same object)' if x['tight'] else ''}, "
              f"{x['detail']}: {x['title'][:110]}  {x['url']}")
    if len(a) > 8:
        print(f"  ... {len(a) - 8} more")
    print("  (PIN ancestors: see r1b_pin_rate_ted.py; Polish national calls: their plan line, p1_plan_citations.py)")
    if not a:
        print("  no expiring-contract or failed-tender ancestor on TED")


if __name__ == "__main__" and len(sys.argv) > 1:
    sys.stdout.reconfigure(encoding="utf-8")  # Polish/Nordic titles print readably on a Windows console
    tree(sys.argv[1]); sys.exit()

r1 = pd.read_csv(EVID / "r1b_pin_rate_ted_cases.csv")
r1 = r1[r1.ted_error.isna()]
rows, got = [], []
for x in r1.itertuples():
    pub = x.call_url.rsplit("/", 1)[-1]
    c, res = fetch(pub)
    if not c or res is None:
        continue
    got.append((x, c, res, {p[:4] for p in c.get("classification-cpv", [])}, obj(title(c), name(c))))
sh = [(g[3], g[4]) for g in got]; random.Random(7).shuffle(sh)
for (x, c, res, cpv4, ow), (pc, pw) in zip(got, sh):
    d = day(c["publication-date"])
    a, pa = ancestors(c, res, cpv4, ow), ancestors(c, res, pc, pw)
    sp = lambda s: {x for x in s if not x.endswith("00")}  # robustness: division-level classes (e.g. 3300) never count
    xs, pxs = ancestors(c, res, sp(cpv4), ow), ancestors(c, res, sp(pc), pw)
    pin = isinstance(x.tight_pin_date, str) and x.tight_pin_date > ""
    if pin:
        a.append({"type": "PIN", "tight": True, "date": day(x.tight_pin_date), "detail": "prior information notice", "title": "", "url": ""})
    first = lambda l: min((y["date"] for y in l), default=None)
    fl, ft = first(a), first([y for y in a if y["tight"]])
    fp = first(pa + [y for y in a if y["type"] == "PIN"])  # placebo lead: placebo ancestors plus the call's own PIN (in both arms)
    rows.append({"call": title(c), "call_date": d.date(), "call_url": x.call_url, "buyer": name(c), "buyer_result_notices": len(res),
                 "pin": pin, "expiring": any(y["type"] == "expiring contract" for y in a),
                 "expiring_tight": any(y["type"] == "expiring contract" and y["tight"] for y in a),
                 "failed": any(y["type"] == "failed tender" for y in a),
                 "any": bool(a), "any_tight": bool(ft is not None),
                 "placebo_expiring": any(y["type"] == "expiring contract" for y in pa),
                 "placebo_expiring_tight": any(y["type"] == "expiring contract" and y["tight"] for y in pa),
                 "placebo_failed": any(y["type"] == "failed tender" for y in pa),
                 "expiring_specific": any(y["type"] == "expiring contract" for y in xs),
                 "placebo_expiring_specific": any(y["type"] == "expiring contract" for y in pxs),
                 "lead_days": (d - fl).days if fl is not None else None, "placebo_lead_days": (d - fp).days if fp is not None else None, "lead_days_tight": (d - ft).days if ft is not None else None,
                 "ancestors": " | ".join(f"{y['date'].date()} {y['type']}{' (same object)' if y['tight'] else ''}: {y['title'][:80]} {y['url']}"
                                         for y in sorted(a, key=lambda y: y["date"]))})
df = pd.DataFrame(rows)
df.to_csv(EVID / "g1_cases.csv", index=False, encoding="utf-8")
m = lambda s: round(float(s.mean()), 3)
pl_any = df.pin | df.placebo_expiring | df.placebo_failed
pl_tight = df.pin | df.placebo_expiring_tight | df.placebo_failed
out = {"rule": "G1: share of random 2026 TED calls with a public ancestor (PIN, expiring same-class contract of the buyer, "
               "failed same-object tender of the buyer), placebo = another call's CPV and words on the same buyer notices",
       "calls": len(df), "pin_only": m(df.pin),
       "expiring": m(df.expiring), "placebo_expiring": m(df.placebo_expiring),
       "expiring_tight": m(df.expiring_tight), "placebo_expiring_tight": m(df.placebo_expiring_tight),
       "expiring_specific_class": m(df.expiring_specific), "placebo_expiring_specific_class": m(df.placebo_expiring_specific),
       "failed": m(df.failed), "placebo_failed": m(df.placebo_failed),
       "any": m(df["any"]), "placebo_any": m(pl_any), "added_beyond_pin": round(m(df["any"]) - m(df.pin), 3), "placebo_added_beyond_pin": round(m(pl_any) - m(df.pin), 3), "any_tight": m(df.any_tight), "placebo_any_tight": m(pl_tight),
       "any_lead_90d_plus": m(df.lead_days >= 90), "placebo_any_lead_90d_plus": m(df.placebo_lead_days >= 90), "any_lead_180d_plus": m(df.lead_days >= 180), "any_lead_365d_plus": m(df.lead_days >= 365),
       "median_lead_days": float(df.lead_days.median()) if df["any"].any() else None,
       "buyers_capped_100": int((df.buyer_result_notices >= 100).sum())}
(EVID / "g1_coverage.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
