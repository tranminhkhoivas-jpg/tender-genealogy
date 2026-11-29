"""P4 Italy CUP registry read forward (senior review 6): every new CUP is a public investment that may become a tender.

Cohort: the OpenCUP PNRR project list published in February 2024 (cache/it/opencup_pnrr_feb2024.zip: data extracted 9 Feb 2024, published on OpenCUP 19 Feb 2024).
Forward window: tenders (ANAC CIG) published 1 Mar 2024 - 28 Feb 2025 (cache/it/cig_csv_2024_03..2025_02.zip), linked to
CUPs by ANAC's CIG-CUP file (cache/it/cup_csv.zip). All three are Italian open data, downloaded with the user's OK.
- Forward share: of CUPs registered in the 3 months before the snapshot (Nov 2023 - Jan 2024) whose nature needs a
  purchase (works, goods, services), how many got at least one tender (CIG) in the 12-month window; median days from CUP
  registration to the first such CIG.
- Negative control (placebo): CUPs of the same registry and months whose nature is a grant or incentive to a firm or
  person (no purchase needed). A real signal shows a large gap between the two.
Procedure type: most first CIGs are direct awards (affidamento diretto), so for most projects the CUP is the only public
signal before the money is spent; the share with an open call is reported apart (overall and for projects of EUR 5M+).
Limit: CIGs published before Mar 2024 carry no date here, so a CUP may have had an earlier tender; the share counts
"a tender in the next 12 months", not "first tender ever".
Output: evidence/p4_cup_forward.json, evidence/p4_cup_cases.csv (sample of 200 cohort CUPs with their first CIG)
"""
import io, json, re, zipfile
import pandas as pd
from common import EVID, CACHE

IT = CACHE / "it"
if not (IT / "cup_csv.zip").exists():
    print("skip: Italian open-data files not in cache/it (see NEEDS-FROM-USER.md / ACCESS.md); evidence/p4_cup_forward.json kept"); raise SystemExit(0)
X = IT / "x"; X.mkdir(exist_ok=True)
SNAP, W0, W1 = pd.Timestamp("2024-02-09"), pd.Timestamp("2024-03-01"), pd.Timestamp("2025-02-28")
PURCHASE = {"01": "goods", "02": "services", "03": "works"}

pq = X / "pnrr_cups.parquet"
if not pq.exists():
    import openpyxl
    z = zipfile.ZipFile(IT / "opencup_pnrr_feb2024.zip")
    n = [i for i in z.namelist() if i.endswith("progetti_PNRR_febbraio2024.xlsx")][0]
    ws = openpyxl.load_workbook(io.BytesIO(z.read(n)), read_only=True).worksheets[0]
    rows = ws.iter_rows(values_only=True); h = next(rows)
    keep = ["CODICE_CUP", "DATA_GENERAZIONE_COMPLETO", "CODICE_NATURA", "DESCRIZIONE_NATURA", "SOGGETTO_TITOLARE", "COSTO_PROGETTO", "DESCRIZIONE_AGGREGATA", "STATO_PROGETTO"]
    ix = [h.index(k) for k in keep]
    pd.DataFrame([[None if r[i] is None else str(r[i]) for i in ix] for r in rows], columns=keep).to_parquet(pq)
p = pd.read_parquet(pq).drop_duplicates("CODICE_CUP")
p["gen"] = pd.to_datetime(p.DATA_GENERAZIONE_COMPLETO, errors="coerce")
p["natura"] = p.CODICE_NATURA.astype(str).str.zfill(2)

cc = X / "cig_cup.parquet"
if not cc.exists():
    z = zipfile.ZipFile(IT / "cup_csv.zip")
    pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str).to_parquet(cc)
link = pd.read_parquet(cc).dropna()
link = link[link.CUP.isin(set(p.CODICE_CUP))]

cg = X / "cig_window.parquet"
if not cg.exists():
    parts = []
    for f in sorted(IT.glob("cig_csv_20*.zip")):
        z = zipfile.ZipFile(f)
        parts.append(pd.read_csv(z.open(z.namelist()[0]), sep=";", dtype=str, usecols=["cig", "data_pubblicazione", "oggetto_gara", "denominazione_amministrazione_appaltante", "importo_lotto", "tipo_scelta_contraente"]))
    pd.concat(parts).to_parquet(cg)
cig = pd.read_parquet(cg)
cig["pub"] = pd.to_datetime(cig.data_pubblicazione.str[:10], errors="coerce")
cig = cig[(cig.pub >= W0) & (cig.pub <= W1)]
first = link.merge(cig, left_on="CIG", right_on="cig").sort_values("pub").drop_duplicates("CUP")
# a supplier can only bid on a call that is published: open, restricted, competitive or negotiated with a prior call
OPEN = re.compile(r"APERTA|RISTRETTA|PROCEDURA DI GARA|PREVIA INDIZIONE|COMPETITIV|DIALOGO|PARTENARIATO|FASE UNICA|PIU' FASI")
allc = link.merge(cig, left_on="CIG", right_on="cig")
allc["open_call"] = allc.tipo_scelta_contraente.fillna("").str.contains(OPEN)
first_open = allc[allc.open_call].sort_values("pub").drop_duplicates("CUP")

coh = p[(p.gen >= "2023-11-01") & (p.gen < "2024-02-01")].merge(first[["CUP", "cig", "pub", "oggetto_gara", "denominazione_amministrazione_appaltante", "tipo_scelta_contraente"]], left_on="CODICE_CUP", right_on="CUP", how="left")
coh["tendered"] = coh.cig.notna()
coh = coh.merge(first_open[["CUP", "pub"]].rename(columns={"CUP": "CUP_o", "pub": "pub_open"}), left_on="CODICE_CUP", right_on="CUP_o", how="left")
coh["tendered_open"] = coh.pub_open.notna()
coh["lead_days_open"] = (coh.pub_open - coh.gen).dt.days
first_type = coh.merge(first[["CUP", "tipo_scelta_contraente"]], left_on="CODICE_CUP", right_on="CUP", how="left", suffixes=("", "_t"))
coh["lead_days"] = (coh.pub - coh.gen).dt.days
buy, ctl = coh[coh.natura.isin(PURCHASE)], coh[~coh.natura.isin(PURCHASE)]
big = buy[pd.to_numeric(buy.COSTO_PROGETTO, errors="coerce") >= 5_000_000]
# senior review 9: where does the cohort's money go? every distinct contract code (CIG) of the purchase cohort in the window, by procedure
v = allc[allc.CUP.isin(set(buy.CODICE_CUP))].drop_duplicates("cig").copy()
v["eur"] = pd.to_numeric(v.importo_lotto.str.replace(",", ".", regex=False), errors="coerce").fillna(0)
t = v.tipo_scelta_contraente.fillna("")
v["proc"] = "other"
v.loc[t.str.contains("AFFIDAMENTO DIRETTO"), "proc"] = "direct award"
v.loc[t.str.contains("SENZA PREVIA"), "proc"] = "negotiated without publication"
v.loc[v.open_call, "proc"] = "open call"
v.loc[t.str.contains("ACCORDO QUADRO|CONVENZIONE"), "proc"] = "call-off from framework or convention"
g = v.groupby("proc").eur.agg(["count", "sum", "median"])
value_by_procedure = {"cigs": len(v), "eur": round(v.eur.sum()), **{k: {"cigs": int(r["count"]), "eur": round(r["sum"]), "eur_share": round(r["sum"] / v.eur.sum(), 3),
                      "cig_share": round(r["count"] / len(v), 3), "median_eur": round(r["median"])} for k, r in g.iterrows()}}
x = v.drop(v.eur.idxmax())  # the largest contract alone (EUR 398M Oracle licences, a direct award) is over half the direct-award euros
fw = v.oggetto_gara.fillna("").str.contains("ACCORDO QUADRO|CONVENZIONE") | (v.proc == "call-off from framework or convention")
value_by_procedure["direct_award_eur_share_without_largest"] = round(x[x.proc == "direct award"].eur.sum() / x.eur.sum(), 3)
value_by_procedure["open_call_eur_share_without_largest"] = round(x[x.proc == "open call"].eur.sum() / x.eur.sum(), 3)
value_by_procedure["largest_contract"] = {"cig": v.loc[v.eur.idxmax(), "cig"], "eur": round(v.eur.max()), "proc": v.loc[v.eur.idxmax(), "proc"]}
value_by_procedure["framework_or_convention_in_title_cigs"] = int(fw.sum())
v.sort_values("eur", ascending=False).head(20)[["cig", "pub", "eur", "proc", "tipo_scelta_contraente", "oggetto_gara", "denominazione_amministrazione_appaltante"]].to_csv(EVID / "p4_top20_contracts.csv", index=False, encoding="utf-8")
out = {"rule": "P4: a CUP in the public OpenCUP PNRR list (published 19 Feb 2024) -> an ANAC tender (CIG) citing it, 1 Mar 2024 - 28 Feb 2025",
       "pnrr_cups": len(p), "cohort_months": "2023-11..2024-01", "cohort": len(coh),
       "purchase_cups": len(buy), "purchase_tendered_share": round(buy.tendered.mean(), 3),
       "purchase_median_lead_days": float(buy.lead_days.median()),
       "purchase_median_days_from_public_list": float((buy.pub - pd.Timestamp("2024-02-19")).dt.days.median()),  # the list was published 19 Feb 2024: lead from the code being public, not from its registration
       "by_nature": {PURCHASE[k]: {"n": int((g := buy[buy.natura == k]).shape[0]), "tendered": round(g.tendered.mean(), 3)} for k in PURCHASE if (buy.natura == k).any()},
       "purchase_open_call_share": round(buy.tendered_open.mean(), 3), "purchase_open_call_median_lead_days": float(buy.lead_days_open.median()),
       "first_cig_procedure": first_type[first_type.natura.isin(PURCHASE) & first_type.tendered].tipo_scelta_contraente.value_counts(normalize=True).round(3).head(6).to_dict(),
       "cost_5m_plus": {"n": len(big), "tendered": round(big.tendered.mean(), 3), "open_call": round(big.tendered_open.mean(), 3)},
       "works_1m_plus": {"n": len(w1 := buy[(buy.natura == "03") & (pd.to_numeric(buy.COSTO_PROGETTO, errors="coerce") >= 1_000_000)]), "tendered": round(w1.tendered.mean(), 3), "open_call": round(w1.tendered_open.mean(), 3)},  # senior 7: the slice where a competitive call is likely
       "control_cups": len(ctl), "control_tendered_share": round(ctl.tendered.mean(), 3),
       "control_natures": ctl.DESCRIZIONE_NATURA.value_counts().head(5).to_dict(),
       "window_cigs_linked_to_pnrr": int(first.shape[0]),
       "value_by_procedure": value_by_procedure}
(EVID / "p4_cup_forward.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
cols = ["CODICE_CUP", "gen", "DESCRIZIONE_NATURA", "SOGGETTO_TITOLARE", "COSTO_PROGETTO", "DESCRIZIONE_AGGREGATA", "tendered", "cig", "pub", "lead_days", "oggetto_gara", "denominazione_amministrazione_appaltante", "tipo_scelta_contraente"]  # procedure of the first CIG (demo page cites it)
s = buy.sample(min(200, len(buy)), random_state=7)[cols]
s["opencup_url"] = "https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/" + s.CODICE_CUP
s.to_csv(EVID / "p4_cup_cases.csv", index=False, encoding="utf-8")
print(json.dumps(out, ensure_ascii=False))
