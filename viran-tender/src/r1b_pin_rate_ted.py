"""R1 fairness check: how many calls really had a PIN, using TED's full history.

The dataset's TED history starts Dec 2025 and its notice links are incomplete, so the
dataset-only PIN share (r1_pin.py) is a lower bound. Here: a random sample of TED calls
from the dataset; for each, TED is asked for planning notices (form-type = planning)
of the same buyer in the 18 months before the call.
- loose match: shares a 4-digit CPV class (upper bound: big buyers publish many PINs)
- tight match: shares a 4-digit CPV class AND >= 2 title words
Output: evidence/r1b_pin_rate_ted.json, evidence/r1b_pin_rate_ted_cases.csv
"""
import json, re
import pandas as pd
from common import db, ted_search, ted_url, words, EVID

N, SEED = 300, 7
con = db()
calls = con.sql("""select notice_ref, published_at, buyer_name, title, cpv_codes, url from n
                   where source='ted' and notice_type='competition' and buyer_name is not null
                   and published_at >= '2026-01-01'""").df().sample(N, random_state=SEED)
F = ["publication-number", "publication-date", "classification-cpv", "notice-title"]
rows = []
for _, c in calls.iterrows():
    hi = c.published_at.date()
    lo = (c.published_at - pd.Timedelta(days=548)).date()
    name = c.buyer_name.replace('"', "")
    q = (f'buyer-name = "{name}" AND form-type IN (planning) AND '
         f'publication-date >= {lo:%Y%m%d} AND publication-date < {hi:%Y%m%d}')
    res = ted_search(q, F, limit=100)
    cc = {x[:4] for x in (c.cpv_codes if c.cpv_codes is not None else [])}
    cw = words(c.title)
    loose = tight = None
    for p in res.get("notices", []):
        pc = {x[:4] for x in p.get("classification-cpv", [])}
        if not (pc & cc):
            continue
        loose = loose or p
        pw = set().union(*[words(t) for t in p.get("notice-title", {}).values()]) if p.get("notice-title") else set()
        if len(pw & cw) >= 2:
            tight = p; break
    rows.append({"call": c.notice_ref, "call_date": hi.isoformat(), "buyer": c.buyer_name, "call_title": c.title,
                 "call_url": c.url, "ted_error": res.get("error"), "pins_by_buyer": len(res.get("notices", [])),
                 "loose_pin": ted_url(loose["publication-number"]) if loose else "",
                 "tight_pin": ted_url(tight["publication-number"]) if tight else "",
                 "tight_pin_date": tight["publication-date"][:10] if tight else ""})
df = pd.DataFrame(rows)
df.to_csv(EVID / "r1b_pin_rate_ted_cases.csv", index=False, encoding="utf-8")
ok = df[df.ted_error.isna()]
s = {"sample_calls": int(len(df)), "ted_errors": int(df.ted_error.notna().sum()),
     "share_buyer_published_any_pin": round((ok.pins_by_buyer > 0).mean(), 3),
     "share_loose_pin_upper_bound": round((ok.loose_pin != "").mean(), 3),
     "share_tight_pin": round((ok.tight_pin != "").mean(), 3)}
(EVID / "r1b_pin_rate_ted.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(s)
