"""P3 cited registry IDs: tenders print the ID of the public record they come from; the registry is public first.

P1 (Poland) is one instance: a national call cites its line in the buyer's procurement plan. The same rule in other
countries, with IDs found by regex in the Viran dataset (notice text + tender documents), no LLM:
- IT CUP (Codice Unico di Progetto, OpenCUP): every public investment gets one when it is decided.
  Pattern [A-Z]\\d{2}[A-Z]\\d{11}; characters 5-6 are the registration year. Kept only within 40 characters after "CUP".
- IT CUI (Codice Unico di Intervento): the line of the buyer's public purchase/works programme.
  Pattern [LFS]\\d{11}20\\d{2}\\d{5}; the four digits after the 11-digit fiscal code are the programme's first year.
- CZ EU project number (CZ.xx.../yy_ccc/nnnnnnn): yy = year of the funding call the project was registered under.
- RO SMIS: the EU-funds project code (MySMIS), pattern SMIS[ :-]*\\d{5,6} (no year inside: share only).
Lead, level 1 (no network): tender year - year inside the ID. Year-granular, so a lower bound of 0 for same-year IDs.
Lead, level 2 (IT CUP): tender date - OpenCUP "Data di generazione" of the oldest cited CUP (project page, cached).
That is the registration date; OpenCUP may publish it later, so the public lead can be shorter.
Tender date = first notice of the tender in the dataset.
Output: evidence/p3_cited_ids.json, evidence/p3_cited_cases.csv
"""
import html, json, re, time
import requests
import pandas as pd
from common import db, EVID, _cached

RX = {"CUP": re.compile(r"C\.?U\.?P\.?\W{0,40}?([A-Z]\d{2}[A-Z](\d{2})\d{9})\b"),
      "CUI": re.compile(r"\b([LFS]\d{11}(20\d{2})\d{5})\b"),
      "SMIS": re.compile(r"SMIS[ :\-]*(?:cod(?:ul)?\.?\s*)?(\d{5,6})\b", re.I),
      "CZ-EU": re.compile(r"\b(CZ\.[\d.]+/[\d./]+?/(\d{2})_\d{3}/\d{7})")}
COUNTRY = {"CUP": "IT", "CUI": "IT", "SMIS": "RO", "CZ-EU": "CZ"}

con = db()
t = con.sql("""select tender_id::varchar tid, first(country order by published_at, country) country,  -- deterministic: 5 tenders have notices in 2+ countries
                      min(published_at)::date tender_date,
                      any_value(buyer_name) buyer, any_value(title) title, any_value(url) url,
                      string_agg(coalesce(title,'')||' '||coalesce(description,''), ' ') ntext
               from n where country in ('IT','RO','CZ') group by 1""").df()
d = con.sql("""select tender_id::varchar tid, string_agg(text, ' ') dtext from d
               where tender_id in (select tender_id from n where country in ('IT','RO','CZ')) group by 1""").df()
t = t.merge(d, on="tid", how="left")
rows = []
for x in t.itertuples():
    txt = f"{x.ntext} {x.dtext if isinstance(x.dtext, str) else ''}"
    for k, rx in RX.items():
        if COUNTRY[k] != x.country:
            continue
        ids = {}
        for m in rx.finditer(txt):
            yr = None
            if k == "CUP":
                yr = 2000 + int(m.group(2))
            elif k == "CUI":
                yr = int(m.group(2))
            elif k == "CZ-EU":
                yr = 2000 + int(m.group(2))  # year of the EU funding call the project was registered under
            if yr is None or 2003 <= yr <= x.tender_date.year:
                ids[m.group(1)] = yr
        if ids:
            first = min(ids, key=lambda i: (ids[i] or 9999))
            rows.append({"country": x.country, "id_type": k, "tid": x.tid, "tender_date": x.tender_date, "buyer": x.buyer,
                         "title": x.title, "tender_url": x.url, "ids": " ".join(sorted(ids)), "n_ids": len(ids),
                         "first_id": first, "id_year": ids[first],
                         "lead_years": (x.tender_date.year - ids[first]) if ids[first] else None,
                         "has_documents": isinstance(x.dtext, str)})
df = pd.DataFrame(rows)


def opencup(cup):
    """OpenCUP project page -> registration date ('Data di generazione'), decision year, cost, holder, object, programme."""
    def get():
        time.sleep(1)
        r = requests.get(f"{OPENCUP}{cup}", headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        if not r.ok:
            return {"error": r.status_code}
        s = re.sub(r"<script.*?</script>|<style.*?</style>", "", r.text, flags=re.S)
        s = re.sub(r"(\|\s*)+", "| ", html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", "|", s))))
        f = lambda k: (re.search(re.escape(k) + r"\| ([^|]+)\|", s) or [None, None])[1]
        return {"generated": f("Data di generazione"), "decision_year": f("Anno decisione"), "holder": f("Soggetto titolare"),
                "object": f("Struttura/Infrastruttura oggetto dell'intervento"), "cost_eur": f("Totale costo previsto"),
                "programme": f("Strumento di Programmazione")}
    return _cached("opencup", {"cup": cup}, get)


# lead level 2 (Italy): the OpenCUP registration date of the oldest cited CUP
OPENCUP = "https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/"
oc = {c: opencup(c) for c in df.loc[df.id_type == "CUP", "first_id"]}
for k in ["generated", "holder", "object", "cost_eur", "programme"]:
    df["cup_" + k] = df.first_id.map(lambda c: (oc.get(c) or {}).get(k))
df["cup_date"] = pd.to_datetime(df.cup_generated, format="%d/%m/%Y", errors="coerce")
df["lead_days"] = (pd.to_datetime(df.tender_date) - df.cup_date).dt.days
# robustness: a tender citing several CUPs is dated above by its oldest one; also date it by the newest cited CUP
newest = lambda s: max(s.split(), key=lambda i: (int(i[4:6]), i))
df["newest_id"] = [newest(s) if k == "CUP" else "" for s, k in zip(df.ids, df.id_type)]
gen = lambda c: pd.to_datetime((opencup(c) if c else {}).get("generated"), format="%d/%m/%Y", errors="coerce")
df["lead_days_newest"] = (pd.to_datetime(df.tender_date) - df.newest_id.map(gen)).dt.days
df["cup_url"] = df.first_id.map(lambda c: OPENCUP + c).where(df.id_type == "CUP", "")
df.to_csv(EVID / "p3_cited_cases.csv", index=False, encoding="utf-8")
out = {"rule": "P3: tender text or documents cite a registry ID (IT CUP project code, IT CUI programme line, RO SMIS project, CZ EU project number); "
               "lead level 1 = tender year - year inside the ID", "by_type": {}}
for k in RX:
    c = COUNTRY[k]
    base = t[t.country == c]
    g = df[df.id_type == k]
    withdocs = base.dtext.notna()
    r = {"country": c, "tenders": len(base), "tenders_with_documents": int(withdocs.sum()),
         "citing": len(g), "share_all": round(len(g) / len(base), 3) if len(base) else None,
         "share_with_documents": round(int(g.has_documents.sum()) / int(withdocs.sum()), 3) if withdocs.any() else None}
    if g.lead_years.notna().any():
        ly = g.lead_years.dropna()
        r["min_lead_years"] = int(ly.min())
        r.update({"lead_years_dist": {str(int(v)) if v < 4 else "4+": int(n) for v, n in ly.clip(upper=4).value_counts().sort_index().items()},
                  "share_lead_1y_plus": round(float((ly >= 1).mean()), 3)})
    if k == "CUP":
        ld = g.lead_days.dropna()
        r.update({"opencup_found": int(g.cup_date.notna().sum()), "median_lead_days": float(ld.median()),
                  "share_lead_90d_plus": round(float((ld >= 90).mean()), 3), "share_lead_365d_plus": round(float((ld >= 365).mean()), 3),
                  "share_lead_negative": round(float((ld < 0).mean()), 3),
                  "median_lead_days_newest_cup": float(g.lead_days_newest.dropna().median()),
                  "buyers": int(g[g.lead_days.notna()].buyer.nunique()),
                  "median_lead_days_one_per_buyer": float(g[g.lead_days.notna()].groupby("buyer").lead_days.median().median())})
    out["by_type"][k] = r
(EVID / "p3_cited_ids.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
