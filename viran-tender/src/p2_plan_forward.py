"""P2 plan line forward check (Poland): read a buyer's procurement plan the day it is published, then count what came.

P1 starts from tenders and looks back. P2 starts from the plan and looks forward, the way a supplier would use it:
1. Plans: first versions (".../01/P") of 2026 procurement plans published on 4 January days (Board/Search, TenderPlanNotice),
   random PLANS of them (seed 7). From each version-01 PDF, every line of section 1 (below EU thresholds, the
   procedures that go to the BZP bulletin): line id, subject, value in PLN, planned quarter.
2. Outcome: all 2026 BZP contract notices of the same buyer (Board/Search by OrganizationId) up to TODAY; their full text
   (common.bzp_day) says which plan and line they cite. A line counts as tendered when a notice cites the same plan
   (any version) and the cited line text starts like the plan line (first 8 words, normalised), as in P1.
3. Measured: share of planned lines tendered by TODAY, overall and by planned quarter; lead from plan date; and for
   lines with a planned quarter already over, the share still not tendered (dropped, delayed, or bought another way).
   Open list: lines planned for Q4 2026 with no call yet = public, dated predictions that can be checked later.
Output: evidence/p2_plan_lines.csv, evidence/p2_open_plan_lines.csv, evidence/p2_plan_forward.json
"""
from urllib.parse import quote
import io, json, random, re, html, time
import pandas as pd, requests, pypdf
from common import _cached, bzp_day, BZP, CACHE, EVID

SEED, PLANS, TODAY = 7, 150, "2026-11-27"
DAYS = ["2026-01-13", "2026-01-20", "2026-01-27", "2026-02-03"]
PDFS = CACHE / "bzp-plans"; PDFS.mkdir(exist_ok=True)
txt = lambda h: html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", h or "")))
norm = lambda s: re.sub(r"[\W_]+", "", s.lower())
key = lambda s: norm(" ".join(str(s).split()[:8]))[:60]
ROMAN = {"I": 1, "II": 2, "III": 3, "IV": 4}


def search(params):
    def call():
        for i in range(4):
            r = requests.get(f"{BZP}/Board/Search", params=params, timeout=90)
            if r.status_code == 200:
                return r.json()
            time.sleep(3 * (i + 1))
        return []
    return _cached("bzp", {"path": "Board/Search", **params}, call)


def pages(params, cap=60):
    out = []
    for p in range(1, cap + 1):
        r = search({**params, "PageSize": 10, "PageNumber": p})
        out += r
        if len(r) < 10:
            break
    return out


def plan_pdf_text(ver):  # same cache as p1_plan_citations.py
    f = PDFS / (re.sub(r"\W+", "_", ver) + ".txt")
    if not f.exists():
        r = requests.get(f"{BZP}/Board/GetTenderPlanFile", params={"bzpNoticeNumber": ver}, timeout=90)
        t = "\n".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(r.content)).pages) if r.ok and r.content[:4] == b"%PDF" else ""
        f.write_text(t, encoding="utf-8")
    return f.read_text(encoding="utf-8")


def lines(t, year):
    """Section 1 lines of a plan PDF: id on its own line, subject until the procedure text, then 'value PLN', then quarter."""
    s1 = t.split("2. Zamówienia o wartości równej lub przekraczającej progi unijne")[0]
    out = []
    for m in re.finditer(r"^(1\.\d+\.\d+)\s*\n(.*?)(?=^1\.\d+\.\d+\s*\n|\Z)", s1, re.S | re.M):
        body = m.group(2)
        subj = re.split(r"Zamówienie udzielane|Tryb |Procedura |Umowa ramowa|\d[\d  ]*,\d{2} PLN", body)[0]
        subj = " ".join(subj.split())
        val = re.search(r"(\d[\d  ]*,\d{2}) PLN", body)
        q = re.search(r"PLN\s*(?:(I|II|III|IV)\s*kw(?:\.|arta[łl])\s*(\d{4})|\n\s*([1-4])\s*\n|\s*([1-4])(?:/[1-4])?\s*kwarta[łl])", body)
        pq = (f"{q.group(2)}-Q{ROMAN[q.group(1)]}" if q.group(1) else f"{year}-Q{q.group(3) or q.group(4)}") if q else None
        if len(subj) >= 5:
            out.append({"line_id": m.group(1), "subject": subj[:200], "planned_q": pq,
                        "value_pln": float(re.sub(r"[  ]", "", val.group(1)).replace(",", ".")) if val else None})
    return out


rnd = random.Random(SEED)
plans = [p for d in DAYS for p in pages({"NoticeType": "TenderPlanNotice", "PublicationDateFrom": d, "PublicationDateTo": d})]
plans = sorted({p["noticeNumber"]: p for p in plans if p["noticeNumber"].endswith("/01/P")}.values(), key=lambda p: p["noticeNumber"])
pick = rnd.sample(plans, min(PLANS, len(plans)))
rows = []
for p in pick:
    t = plan_pdf_text(p["noticeNumber"])
    dm = re.search(r"w dniu (\d{1,2})\.(\d{2})\.(\d{4})", t)
    if not t or not dm:
        continue
    pdate = f"{dm.group(3)}-{dm.group(2)}-{int(dm.group(1)):02d}"
    pl = lines(t, p["noticeNumber"][:4])
    # the buyer's 2026 contract notices, then their full text from the day's notice list (plan citation, fields 2.9-2.10)
    cn = pages({"NoticeType": "ContractNotice", "OrganizationId": p["organizationId"], "PublicationDateFrom": "2026-01-01",
                "PublicationDateTo": TODAY})
    cites = []
    for c in cn:
        day = c["publicationDate"][:10]
        full = next((x for x in bzp_day(day) if x["noticeNumber"] == c["noticeNumber"]), None)
        b = txt(full.get("htmlBody")) if full else ""
        pn = re.search(r"Numer planu postępowań w BZP: (\d{4}/BZP \d{8})/", b)
        ln = re.search(r"Identyfikator pozycji planu postępowań: (\S+) (.+?) 2\.11\.\)", b)
        if pn and ln and pn.group(1) == p["bzpNumber"]:
            cites.append((day, c["noticeNumber"], key(ln.group(2)), c.get("orderObject") or ""))
    for l in pl:
        k = key(l["subject"])
        hit = sorted(c for c in cites if k and (c[2].startswith(k[:40]) or k.startswith(c[2][:40])))
        rows.append({"buyer": p["organizationName"], "plan": p["noticeNumber"], "plan_date": pdate, **l,
                     "buyer_notices_2026": len(cn), "tendered": bool(hit), "tender": hit[0][1] if hit else "",
                     "tender_date": hit[0][0] if hit else "", "tender_title": hit[0][3] if hit else "",
                     "plan_url": f"{BZP}/Board/GetTenderPlanFile?bzpNoticeNumber={quote(p['noticeNumber'])}",
                     "tender_url": f"{BZP}/Board/GetNoticePdf?noticeNumber={quote(hit[0][1])}" if hit else ""})
df = pd.DataFrame(rows)
df["lead_days"] = (pd.to_datetime(df.tender_date.replace("", None)) - pd.to_datetime(df.plan_date)).dt.days
df.to_csv(EVID / "p2_plan_lines.csv", index=False, encoding="utf-8")
over = df[df.planned_q.notna() & (df.planned_q <= "2026-Q3")]  # planned quarter already over on TODAY
q4 = df[df.planned_q == "2026-Q4"]
op = q4[~q4.tendered].sort_values("value_pln", ascending=False)
op.to_csv(EVID / "p2_open_plan_lines.csv", index=False, encoding="utf-8")
out = {"rule": "P2: line in a buyer's first 2026 procurement plan (section 1, below EU thresholds) -> BZP contract notice of the "
               "same buyer citing that plan and line, by " + TODAY,
       "plans_listed": len(plans), "plans_read": int(df.plan.nunique()) if len(df) else 0, "lines": len(df),
       "share_tendered": round(df.tendered.mean(), 3) if len(df) else None,
       "median_lead_days": float(df.lead_days.median()) if df.tendered.any() else None,
       "share_tendered_by_planned_q": {q: {"n": int(len(g)), "tendered": round(g.tendered.mean(), 3)}
                                       for q, g in df[df.planned_q.notna()].groupby("planned_q") if q.startswith("2026")},
       "lines_quarter_over": len(over), "share_quarter_over_tendered": round(over.tendered.mean(), 3) if len(over) else None,
       "q4_lines": len(q4), "q4_open": len(op), "q4_open_value_pln": float(op.value_pln.sum()) if len(op) else 0,
       "share_planned_quarter_known": round(df.planned_q.notna().mean(), 3) if len(df) else None}
(EVID / "p2_plan_forward.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
