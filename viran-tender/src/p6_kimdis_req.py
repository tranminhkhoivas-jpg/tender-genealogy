"""P6 Greek KIMDIS primary requests: the P5 lead checked against its own registry.

P5 found Greek tender documents citing KIMDIS primary-request numbers (shape 99AAA999999999, e.g. 25REQ018173162).
Each is looked up in KIMDIS's open-data API (cerpp.eprocurement.gov.gr/khmdhs-opendata/request, public, no key).
For every Greek tender that cites one, the earliest cited request is compared with the tender's first publication:
- signedDate: the date the buyer signed the request (the decision to buy; printed on the record)
- submissionDate: the date the current version of the record was uploaded. A record edited after the tender carries a
  later date, so "uploaded before the tender" is a lower bound on how often the request was public in time.
No placebo: this is a registry check (is the cited parent dated before the child?), like P3's OpenCUP check.
Only reference numbers, dates, buyer (public body) and title are kept; contact fields are dropped.
Output: evidence/p6_kimdis_req.json, evidence/p6_kimdis_req_cases.csv
"""
import json, re, urllib.request
import pandas as pd
from common import db, EVID, _cached

API = "https://cerpp.eprocurement.gov.gr/khmdhs-opendata/request?page=0"
REQ = re.compile(r"(?<![A-Za-z0-9])\d{2}REQ\d{9}(?![A-Za-z0-9])")


def lookup(ref):
    def fetch():
        r = urllib.request.Request(API, data=json.dumps({"referenceNumber": ref}).encode(), headers={"Content-Type": "application/json"})
        try:
            c = (json.loads(urllib.request.urlopen(r, timeout=30).read()).get("content") or [{}])[0]
        except Exception as e:
            return {"error": str(e)[:100]}
        return {k: c.get(k) for k in ("referenceNumber", "title", "signedDate", "submissionDate", "noticeRefNo")} | \
               {"buyer": (c.get("organization") or {}).get("value")}
    return _cached("kimdis", {"ref": ref}, fetch)


con = db()
rows = con.execute("""select d.tender_id::varchar tid, min(n.published_at) pub, string_agg(substr(d.text, 1, 60000), ' ') txt
                      from d join n on d.tender_id = n.tender_id where n.country = 'EL' and d.text like '%REQ%' group by 1""").fetchall()
out = []
for tid, pub, txt in rows:
    refs = sorted(set(REQ.findall(txt or "")))
    recs = [r for r in (lookup(x) for x in refs) if r.get("signedDate")]
    if not recs:
        continue
    r = min(recs, key=lambda r: r["signedDate"])
    p = pd.Timestamp(pub).tz_localize(None).normalize() if pd.Timestamp(pub).tzinfo else pd.Timestamp(pub).normalize()
    out.append({"tender_id": tid, "tender_published": p.date(), "req": r["referenceNumber"], "req_signed": r["signedDate"],
                "req_uploaded": str(r["submissionDate"])[:10], "days_signed_before": (p - pd.Timestamp(r["signedDate"])).days,
                "uploaded_before_tender": pd.Timestamp(str(r["submissionDate"])[:10]) < p, "buyer": r["buyer"], "req_title": r["title"],
                "req_url": f"https://cerpp.eprocurement.gov.gr/khmdhs-opendata/request (referenceNumber {r['referenceNumber']})"})
df = pd.DataFrame(out)
df.to_csv(EVID / "p6_kimdis_req_cases.csv", index=False, encoding="utf-8")
s = {"tenders_citing_req": len(rows), "found_in_kimdis": len(df), "signed_before_tender": round((df.days_signed_before > 0).mean(), 3),
     "median_days_signed_before": float(df.days_signed_before.median()), "uploaded_before_tender": round(df.uploaded_before_tender.mean(), 3),
     "median_days_uploaded_before_if_before": float(df[df.uploaded_before_tender].pipe(
         lambda x: (pd.to_datetime(x.tender_published) - pd.to_datetime(x.req_uploaded)).dt.days.median()))}
(EVID / "p6_kimdis_req.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(json.dumps(s, indent=1))
