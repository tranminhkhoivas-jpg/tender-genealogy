"""Angle miner, stage A: find 'self-cited triggers' in tender documents.

Idea: a tender's own documents often say WHY the purchase happens and WHEN that was
decided (a council decision of a date, a project plan, an EU grant, the current
contract ending, a new building). Each such passage is a candidate early signal.
Stage A is pure rules (regex lexicon, transparent): it cuts passages that contain a
trigger word AND a year, scores them, keeps the best per tender.
Output: evidence/miner_snippets.parquet (tender_id, family, snippet, ...).
Stage B (miner_llm.py) turns snippets into dated, typed triggers.
"""
import re
import pandas as pd
from common import db, EVID

LEX = {  # family -> regex (case-insensitive). Edit here to add an angle.
 "decision":  r"päätö[sk]|päättä|beslut|vedtak|vedtatt|beschlo|beschluss|délibér|decisión|acuerdo de|delibera|uchwał|besluit|rozhodnut",
 "council":   r"valtuust|kunnanhallit|kaupunginhallit|lautakun|fullmäktige|kommunstyrels|regionstyrels|kommunestyre|bystyre|fylkesting|formannskap|gemeinderat|stadtrat|kreistag|conseil municipal|conseil d'administration|pleno|consiglio|gemeenteraad|zastupitelstv",
 "plan_budget": r"hankesuunnitelm|tarveselvity|talousarvi|investointiohjelm|investeringsplan|investeringsbudget|budget 20|haushalt|investissement|presupuesto|bilancio|wieloletni",
 "funding":   r"\bEAKR\b|\bERDF\b|\bRRF\b|elpymis|nextgeneration|interreg|horizon europe|\bCEF\b|avustus|tilskudd|förder|subvenci|\bPNRR\b|\bPRR\b|\bKPO\b|funding decision|grant agreement|rahoituspäätö",
 "prior_contract": r"sopimus päättyy|nykyi\w+ sopimu|voimassa olev\w+ sopimu|nuvarande avtal|avtalet löper ut|befintligt avtal|eksisterende avtale|nåværende avtale|current contract|existing contract|bestehende\w* vertrag|laufende\w* vertrag|contrat actuel|marché actuel|contrato actual|contratto in scadenza|contratto vigente|obecn\w+ umow|huidige overeenkomst",
 "building":  r"rakennuslupa|uudisrakennu|peruskorjau|laajennu|neubau|erweiterungsbau|byggetillatelse|nybygg|bygglov|nybyggnad|new building|construction of|permis de construire|nuevo edificio|nuovo edificio|budowa",
 "law_strategy": r"lakimuutos|lainsäädän|uusi laki|strategi|direktiivi|asetuks|regulation \(eu\)|gesetz|nouvelle loi|nueva ley",
}
YEAR = re.compile(r"\b(20(1[5-9]|2[0-8]))\b")
PAT = {k: re.compile(v, re.I) for k, v in LEX.items()}
WIN, MAX_PER_TENDER = 350, 5


def snippets(text):
    out = []
    for fam, p in PAT.items():
        for m in p.finditer(text):
            a, b = max(0, m.start() - WIN), min(len(text), m.end() + WIN)
            s = text[a:b]
            if not YEAR.search(s):
                continue
            score = sum(len(q.findall(s)) for q in PAT.values()) + len(YEAR.findall(s))
            out.append((score, a, fam, " ".join(s.split())))
    out.sort(reverse=True)
    kept, used = [], []
    for sc, a, fam, s in out:          # drop overlapping windows
        if any(abs(a - u) < WIN for u in used):
            continue
        used.append(a); kept.append((fam, sc, s))
        if len(kept) >= MAX_PER_TENDER:
            break
    return kept



def tender_rows(args):
    tid, items = args
    cand = []
    for ref, fn, text in items:
        for fam, sc, s in snippets(text[:400_000]):
            cand.append((sc, fam, s, fn, ref))
    cand.sort(reverse=True)
    return [{"tender_id": tid, "notice_ref": ref, "filename": fn, "family": fam, "score": sc, "snippet": s}
            for sc, fam, s, fn, ref in cand[:MAX_PER_TENDER]]


def main():
    import duckdb, multiprocessing as mp
    from common import DOCS
    tids = [r[0] for r in duckdb.sql(f"select distinct tender_id from '{DOCS}'").fetchall()]
    rows, CH = [], 400
    with mp.Pool(max(1, mp.cpu_count() - 1)) as pool:
        for i in range(0, len(tids), CH):
            part = duckdb.sql(f"select tender_id, notice_ref, filename, text from '{DOCS}' where text is not null and length(text) > 200 and tender_id in (select unnest(?))", params=[tids[i:i+CH]]).fetchall()
            groups = {}
            for tid, ref, fn, text in part:
                groups.setdefault(tid, []).append((ref, fn, text))
            for r in pool.imap_unordered(tender_rows, groups.items(), chunksize=4):
                rows.extend(r)
            print(f"{min(i+CH, len(tids))}/{len(tids)} tenders", flush=True)
    df = pd.DataFrame(rows)
    df.to_parquet(EVID / "miner_snippets.parquet", index=False)
    print(len(df), "snippets from", df.tender_id.nunique(), "tenders")
    print(df.family.value_counts().to_string())


if __name__ == "__main__":
    main()
