"""P5 ID-shape miner: which parent-record IDs do tender documents print? Found by the documents, not by us.

Every ID-like token (letters and digits, 9-29 chars) in the first 60k characters of each document is reduced to its shape
(letter -> A, digit -> 9, punctuation kept). Shapes are ranked per country by the number of distinct buyers that print them,
so one buyer's internal file numbers do not rank. A short hand-written stop-list drops law citations, IBANs, VAT ids, dates.
What is left are the registries tenders cite: the method rediscovers the Polish plan line and the Italian CUP that we first
found by reading, and surfaces schemes we did not look for. No LLM; the stop-list and the labels in LABELS/READING are ours.
Idea: senior review 8 (board post senior-info-viran-id-shape-miner.md).
Output: evidence/p5_id_shapes.csv (country, shape, tenders, buyers, share of the country's tenders with documents, examples)
"""
import re, json
from collections import defaultdict
import pandas as pd
from common import db, EVID

TOK = re.compile(r"(?<![A-Za-z0-9])[A-Z0-9][A-Z0-9./_-]{7,27}[A-Z0-9](?![A-Za-z0-9])")
shape = lambda t: re.sub(r"[0-9]", "9", re.sub(r"[A-Z]", "A", t))
# ponytail: hand-written stop-list (like the miner lexicon); extend when a new country brings new false friends
STOP_SHAPE_RE = re.compile(r"^(?:9{2,4}/9{1,4}/A{1,4}|9+/A+/9+|99999A9999|9999-99-99A99|AA\.A_\..*|9AAA\.A_\..*|A\.9+/9+|A\.9+-9+|A9+-9-9|AAA-9{4}-99-99-9+|9\.9-A+|99\.A+|9\.9+A-9|"
                           r"AAAAAA99A99A999A|99999999A|A9999999A|A99999999|9999999AA|AA\.AA\.9999|9999-AA-AA|AAA/AAA9+|AAA-9+)$")
# EU law (2014/24/EU), Official Journal refs, statute refs (N.165/2001, FOR-2017-..., R.2132-12), template text (XX.XX.2024),
# personal and company tax ids (IT codice fiscale, ES DNI/NIF/CIF, IE PPS): none is a parent record, and personal ids must not be kept
STOP_RE = re.compile(r"^(?:[A-Z]{2}\d{2}[A-Z0-9]{10,}|[A-Z]{2}\d{8,12}|\d{9,}|[A-Z]+|\d+[./-]\d+[./-]\d+|LEGI.*|JORF.*|ESPD.*|ISO.*|WCMS.*)$")  # IBAN, VAT, numbers, dates
LABELS = {  # (country, shape) -> (registry, proof level); checked by us in P1-P4
    ("IT", "A99A99999999999"): ("CUP project code (OpenCUP)", "dated both ends (P3, P4)"),
    ("IT", "A99999999999999999999"): ("CUI programme code (MIT three-year plan)", "year only (P3)"),
    ("CZ", "AA.99.99.99/99/99_999/9999999"): ("EU project number (CZ operational programmes)", "dated both ends for a sample (P3)"),
    ("PL", "99999999/99/A"): ("BZP procurement plan line", "dated both ends (P1, P2)"),
}
READING = {  # our reading of the examples only, NOT checked against the registry: a lead for the next country, not a result
    ("EL", "99AAAA999999999"): "KIMDIS procurement record (PROC), year in prefix",
    ("EL", "99AAA999999999"): "KIMDIS primary request (REQ), checked in KIMDIS open data by P6 (p6_kimdis_req.py); in 78 of 80 tenders citing both, its running number is lower than the PROC record's (order, not a date)",
    ("RO", "9999999_9999_AAAAA9999999"): "SEAP annual procurement plan line (PAAP), buyer tax id + plan year",
    ("RO", "99999999_9999_AAAAA9999999"): "SEAP annual procurement plan line (PAAP), buyer tax id + plan year",
    ("PL", "AAAA.99.99-AA.99-9999/99"): "EU regional programme project number (FE...), call year at the end",
    ("LV", "9.9.9.9/9/99/A/999"): "EU funds project number, year inside",
    ("FI", "AA/9999/9999"): "government case number with year (VN = Valtioneuvosto); 2 of 2 examples not found on the public project register (valtioneuvosto.fi/hanke, checked 28 Nov 2026), so likely an internal case file, not a public early signal",
    ("SK", "AAA-AAAAA-999-9999-AA-AAAA"): "EU-funded project code (EFRR = ERDF), year inside",
    ("CZ", "A9999-999999"): "NEN procedure id (the procedure itself, not a parent)",
    ("HU", "AAA999999999999"): "EKR procedure id (the procedure itself, not a parent)",
    ("NL", "AA-999999"): "TenderNed id (the procedure itself, not a parent)",
}

con = db()
t = con.sql("""select tender_id::varchar tid, first(country order by published_at, country) country,
               first(coalesce(buyer_id, buyer_name) order by published_at) buyer, year(min(published_at)) pub_year from n group by 1""").df().set_index("tid")
YEAR = {  # shapes with a year inside: where to read it (our reading of the format); year lead = tender year - ID year
    ("EL", "99AAA999999999"): lambda t: 2000 + int(t[:2]), ("EL", "99AAAA999999999"): lambda t: 2000 + int(t[:2]),
    ("RO", "9999999_9999_AAAAA9999999"): lambda t: int(t.split("_")[1]), ("RO", "99999999_9999_AAAAA9999999"): lambda t: int(t.split("_")[1]),
    ("PL", "AAAA.99.99-AA.99-9999/99"): lambda t: 2000 + int(t[-2:]), ("FI", "AA/9999/9999"): lambda t: int(t.split("/")[2]),
    ("LV", "9.9.9.9/9/99/A/999"): lambda t: 2000 + int(t.split("/")[2]), ("SK", "AAA-AAAAA-999-9999-AA-AAAA"): lambda t: int(t.split("-")[3]),
}
yrs = defaultdict(dict)  # (country, shape) -> tender id -> earliest ID year cited
docs = con.execute("select tender_id::varchar tid, substr(text, 1, 60000) txt from d where text is not null")
seen = defaultdict(set)  # (country, shape) -> tender ids
ex = defaultdict(list)
with_docs = set()
while True:
    rows = docs.fetchmany(2000)
    if not rows:
        break
    for tid, txt in rows:
        with_docs.add(tid)
        c = t.country.get(tid)
        for tok in set(TOK.findall(txt or "")):
            if not (re.search(r"[A-Z]", tok) and re.search(r"\d", tok)) or STOP_RE.match(tok):
                continue
            k = (c, shape(tok))
            if STOP_SHAPE_RE.match(k[1]):
                continue
            seen[k].add(tid)
            if k in YEAR:
                y = YEAR[k](tok)
                yrs[k][tid] = min(y, yrs[k].get(tid, y))
            if len(ex[k]) < 3 and tok not in ex[k]:
                ex[k].append(tok)
n_docs = pd.Series({tid: t.country.get(tid) for tid in with_docs}).value_counts()


def _year_lead(c, s):
    g = pd.Series({tid: t.pub_year.get(tid) - y for tid, y in yrs.get((c, s), {}).items()}, dtype=float)
    return {"year_cases": len(g), "id_year_before_tender_year": round((g >= 1).mean(), 3) if len(g) else None,
            "median_year_gap": float(g.median()) if len(g) else None}


out = []
for (c, s), tids in seen.items():
    b = t.loc[list(tids), "buyer"].nunique()
    if b >= 8:
        lab = LABELS.get((c, s), ("unknown", "found"))
        out.append({"country": c, "shape": s, "tenders": len(tids), "buyers": b, "share": round(len(tids) / n_docs.get(c, 1), 3),
                    "examples": " ".join(ex[(c, s)]), "registry": lab[0], "proof": lab[1], "our_reading_unchecked": READING.get((c, s), ""),
                    **_year_lead(c, s)})
df = pd.DataFrame(out).sort_values(["country", "buyers"], ascending=[True, False])
df.to_csv(EVID / "p5_id_shapes.csv", index=False, encoding="utf-8")
known = df[df.registry != "unknown"]
summary = {"tenders_with_documents": len(with_docs), "shapes_kept": len(df), "countries": int(df.country.nunique()),
           "known_rediscovered": int(len(known)), "known_rank_in_country": {f"{r.country} {r.registry}": int((df[df.country == r.country].buyers > r.buyers).sum()) + 1
                                                                          for r in known.itertuples()}}
(EVID / "p5_id_shapes.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
print(json.dumps(summary, indent=1))
print(df.groupby("country").head(4)[["country", "shape", "tenders", "buyers", "examples"]].to_string(index=False))
