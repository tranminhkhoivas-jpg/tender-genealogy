"""Rule R4 - Trigger chains: one public trigger -> several tenders (sibling-tender rule).

Many tenders quote the SAME source event: a funding contract number, a council decision
number, a grant agreement. When two or more tenders of the same buyer quote the same
reference, the first tender is itself an early warning for the rest.
Rule (explicit): a trigger reference R quoted in tender T1 -> expect more tenders of the
same buyer citing R; lead = later tender date - T1 date.
Reference = a token in the quote with >= 4 digits and a separator (/ . - _), e.g.
"2052/50/I.3.3./11.12.2024" or "UDA-FEPD.08.02.-IZ.00-0004/24-00"; plain dates are not refs.
Output: evidence/trigger_chains.csv (one row per chain), evidence/trigger_chains_summary.json
"""
import json, re
import pandas as pd
from common import EVID

src = EVID / "miner_triggers.csv"
if not src.exists():
    print("skip: no miner_triggers.csv yet (run miner_llm.py)"); raise SystemExit(0)
t = pd.read_csv(src)
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9./_-]*[/._-][A-Za-z0-9./_-]*[A-Za-z0-9]")
DATE = re.compile(r"^\d{1,4}[./-]\d{1,2}[./-]\d{1,4}$|^\d{4}[-/]\d{4}$")


def refs(q):
    out = set()
    for m in REF.findall(str(q)):
        m = m.strip("./-_")
        if sum(ch.isdigit() for ch in m) >= 4 and not DATE.match(m) and len(m) >= 6:
            out.add(m.upper())
    return out


t["refs"] = t.quote.apply(refs)
x = t.explode("refs").dropna(subset=["refs"])
x = x.drop_duplicates(["refs", "buyer", "tender_id"])
rows = []
for (ref, buyer), g in x.groupby(["refs", "buyer"]):
    if g.tender_id.nunique() < 2:
        continue
    g = g.sort_values("tender_date")
    first, rest = g.iloc[0], g.iloc[1:]
    leads = (pd.to_datetime(rest.tender_date) - pd.to_datetime(first.tender_date)).dt.days
    rows.append({"rule": "R4_CHAIN", "reference": ref, "buyer": buyer, "country": first.country,
                 "trigger_label": first.label, "trigger_date": first.event_date,
                 "tenders": g.tender_id.nunique(),
                 "first_tender_date": first.tender_date, "first_tender": first.tender_title, "first_url": first.tender_url,
                 "later_dates": "; ".join(rest.tender_date.astype(str)),
                 "later_urls": " ".join(rest.tender_url.astype(str)),
                 "median_lead_after_first": float(leads.median()), "max_lead_after_first": int(leads.max())})
c = pd.DataFrame(rows)
# several references quoted by the same tenders (programme code + call no.) = one chain
if len(c):
    c["key"] = c.first_url + "|" + c.later_urls
    c = c.drop_duplicates(["buyer", "key"]).drop(columns="key")
if len(c):
    c = c.sort_values(["tenders", "max_lead_after_first"], ascending=False)
c.to_csv(EVID / "trigger_chains.csv", index=False, encoding="utf-8")
s = {"rule": "R4_CHAIN: same quoted trigger reference in >= 2 tenders of one buyer",
     "chains": int(len(c)), "tenders_in_chains": int(c.tenders.sum()) if len(c) else 0,
     "later_tenders_warned": int((c.tenders - 1).sum()) if len(c) else 0,
     "median_lead_after_first": float(c.median_lead_after_first.median()) if len(c) else None,
     "chains_with_lead_30plus": int((c.max_lead_after_first >= 30).sum()) if len(c) else 0}
(EVID / "trigger_chains_summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(s)
