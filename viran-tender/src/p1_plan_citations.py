"""P1 plan line -> tender: Polish tenders cite their own line in the buyer's public procurement plan (senior review 3).

Every Polish national contract notice (BZP, ezamowienia.gov.pl) has fields 2.8-2.10: "included in the procurement
plan: Tak/Nie", the plan number "2026/BZP 00137646/07/P" (version 07) and the plan line "1.2.10 Dostawa części do
pojazdów". The plan is itself a notice in the same official bulletin, published months earlier, with planned quarter
and value per line. So the tender names its own public, dated origin: no fuzzy matching between buyers, no LLM.
1. Sample (seed 7): every BZP ContractNotice of one weekday per month 2026-02 .. 2026-11 (keyless notice API, htmlBody; common.bzp_day pages past the 500 cap).
   Coverage = share of notices saying "Tak".
2. Cases: up to PER random "Tak" notices per day. For each cited plan: its versions (Board/GetArchivalTenderPlanVersions),
   then version PDFs from 01 upward (Board/GetTenderPlanFile) until one contains the line text; that version's
   publication date ("Zamieszczony ... w dniu D.MM.YYYY") is the first public date of the line.
   Lead = tender date - that date; planned quarter and value are read from the same plan line.
Output: evidence/p1_plan_cases.csv, evidence/p1_plan_summary.json. Answers and PDFs cached in cache/.
"""
import io, json, random, re, html, time
import pandas as pd, requests, pypdf
from common import _cached, bzp_day, CACHE, EVID

API = "https://ezamowienia.gov.pl/mo-board/api/v1"
SEED, PER = 7, 15
DAYS = ["2026-02-03", "2026-03-03", "2026-04-07", "2026-05-05", "2026-06-02", "2026-07-07", "2026-08-04", "2026-09-01",
        "2026-10-06", "2026-11-03"]
PDFS = CACHE / "bzp-plans"; PDFS.mkdir(exist_ok=True)
txt = lambda h: html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", h or "")))
norm = lambda s: re.sub(r"[\W_]+", "", s.lower())


def get(path, params):
    def call():
        for i in range(4):
            r = requests.get(f"{API}/{path}", params=params, timeout=90)
            if r.status_code == 200:
                return r.json()
            time.sleep(3 * (i + 1))
        return {"error": r.status_code}
    return _cached("bzp", {"path": path, **params}, call)


def plan_pdf_text(ver):
    f = PDFS / (re.sub(r"\W+", "_", ver) + ".txt")
    if not f.exists():
        r = requests.get(f"{API}/Board/GetTenderPlanFile", params={"bzpNoticeNumber": ver}, timeout=90)
        t = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(r.content)).pages) if r.ok and r.content[:4] == b"%PDF" else ""
        f.write_text(t, encoding="utf-8")
    return f.read_text(encoding="utf-8")


rnd = random.Random(SEED)
notices, cases = [], []
for d in DAYS:
    for x in bzp_day(d):  # all notices of the day (the API caps one answer at 500)
        t = txt(x.get("htmlBody"))
        m = re.search(r"ujęte w planie postępowań: (Tak|Nie)", t)
        p = re.search(r"Numer planu postępowań w BZP: (\d{4}/BZP \d{8})/(\d+)/P", t)
        l = re.search(r"Identyfikator pozycji planu postępowań: (\S+) (.+?) 2\.11\.\)", t)
        notices.append({"day": d, "notice": x["noticeNumber"], "buyer": x["organizationName"], "object": x.get("orderObject"),
                        "date": x["publicationDate"][:10], "in_plan": m.group(1) if m else None,
                        "plan": p.group(1) if p else None, "plan_ver": int(p.group(2)) if p else None,
                        "line_id": l.group(1) if l else None, "line": l.group(2).strip() if l else None})
nd = pd.DataFrame(notices)
tak = nd[(nd.in_plan == "Tak") & nd.plan.notna() & nd.line.notna()]
pick = pd.concat([g.sample(min(PER, len(g)), random_state=SEED) for _, g in tak.groupby("day")])
for x in pick.itertuples():
    found = None
    for v in range(1, int(x.plan_ver) + 1):  # versions are separate notices: the first one holding the line is its first public date
        ver = f"{x.plan}/{v:02d}/P"
        t = plan_pdf_text(ver)
        if not t:
            continue
        flat = norm(t)
        key = norm(" ".join(x.line.split()[:8]))[:60]
        if key and key in flat:
            dm = re.search(r"w dniu (\d{1,2})\.(\d{2})\.(\d{4})", t)
            keep = [i for i, ch in enumerate(t) if norm(ch)]  # raw index of every char that survives norm()
            end = keep[min(flat.index(key) + len(key), len(keep) - 1)]
            tail = t[end: end + 800]
            # planned quarter after the value: "I kw. 2026" / "III kwartał 2026", or a bare 1-4 (plan year) in another layout
            q = re.search(r"PLN\s*(?:(I|II|III|IV)\s*kw(?:\.|arta[łl])\s*(\d{4})|\n\s*([1-4])\s*\n|\s*([1-4])(?:/[1-4])?\s*kwarta[łl])", tail)
            val = re.search(r"(\d[\d  ]*,\d{2}) PLN", tail)
            found = {"first_ver": ver, "plan_date": f"{dm.group(3)}-{dm.group(2)}-{int(dm.group(1)):02d}" if dm else None,
                     "planned_q": (f"{q.group(2)}-Q{['I', 'II', 'III', 'IV'].index(q.group(1)) + 1}" if q.group(1)
                                   else f"{x.plan[:4]}-Q{q.group(3) or q.group(4)}") if q else None,
                     "planned_value_pln": float(re.sub(r"[  ]", "", val.group(1)).replace(",", ".")) if val else None}
            break
    cases.append({"buyer": x.buyer, "tender": x.notice, "tender_date": x.date, "object": x.object, "plan_line": f"{x.line_id} {x.line}",
                  "plan_cited": f"{x.plan}/{int(x.plan_ver):02d}/P", **(found or {"first_ver": None, "plan_date": None, "planned_q": None,
                                                                            "planned_value_pln": None})})
cs = pd.DataFrame(cases)
cs["lead_days"] = (pd.to_datetime(cs.tender_date) - pd.to_datetime(cs.plan_date)).dt.days
cs["tender_q"] = pd.to_datetime(cs.tender_date).dt.to_period("Q").astype(str).str.replace("Q", "-Q")
from urllib.parse import quote
cs["plan_url"] = cs.first_ver.map(lambda v: f"{API}/Board/GetTenderPlanFile?bzpNoticeNumber={quote(v)}" if isinstance(v, str) else "")
cs["tender_url"] = cs.tender.map(lambda v: f"{API}/Board/GetNoticePdf?noticeNumber={quote(v)}")
ok = cs[cs.lead_days.notna() & (cs.lead_days >= 0)]
kq = ok[ok.planned_q.notna()]  # planned quarter is free text in the plan PDFs; only parsed layouts count
cs.to_csv(EVID / "p1_plan_cases.csv", index=False, encoding="utf-8")
out = {"rule": "P1: BZP contract notice cites its own line in the buyer's procurement plan (fields 2.8-2.10); "
               "lead = tender date - publication date of the first plan version holding that line",
       "notices_read": len(nd), "days": DAYS, "share_in_plan": round((nd.in_plan == "Tak").mean(), 3),
       "cases": len(cs), "line_found_in_plan": int(cs.plan_date.notna().sum()), "dated_cases": len(ok),
       "median_lead_days": float(ok.lead_days.median()) if len(ok) else None,
       "share_lead_90d_plus": round((ok.lead_days >= 90).mean(), 3) if len(ok) else None,
       "share_lead_30d_plus": round((ok.lead_days >= 30).mean(), 3) if len(ok) else None,
       "share_lead_under_14d": round((ok.lead_days < 14).mean(), 3) if len(ok) else None,  # line added to the plan just before the call
       "share_in_first_version": round(ok.first_ver.str.endswith("/01/P").mean(), 3) if len(ok) else None,
       "median_lead_days_first_version": float(ok[ok.first_ver.str.endswith("/01/P")].lead_days.median()) if len(ok) else None,
       "share_on_or_before_planned_quarter": round((kq.tender_q <= kq.planned_q).mean(), 3) if len(kq) else None,  # of known quarters
       "share_planned_quarter_known": round(ok.planned_q.notna().mean(), 3) if len(ok) else None}
(EVID / "p1_plan_summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
