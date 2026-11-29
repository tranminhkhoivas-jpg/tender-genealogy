"""Score the sealed predictions (part B) against TED, any day after 28 Nov 2026: "check us in three months" in one command.

1. Checks that out/predictions_2026-11-28.md still has the sha256 published in HUB.md / WRITEUP.md (refuses otherwise).
2. For each part B window: asks TED (keyless) for competition notices of the same buyer (name or identifier, as
   r2c_live_check.py) published from 29 Nov 2026 to min(today, window close); hit = shared 4-digit CPV class.
   The CPV class comes from the award notice's row in evidence/r2_radar.csv (award URL + contract title).
3. Writes out/scoreboard_<today>.md: hits so far, windows settled, and every row with the call URL.
Part A (Polish plan lines) is scored by rerunning src/p2_plan_forward.py with TODAY set to the check date.
Run: python src/score_sealed.py [YYYY-MM-DD]   (default: today; answers are cached in cache/)
"""
import hashlib, sys
from datetime import date
import pandas as pd
from common import ROOT, EVID, ted_search, ted_url, buyer_q

SEALED = "06486997bdc1e0c4216ae5cdef3e11f8eccb2b71087b3a61e3a5ad221931dbd3"
f = ROOT / "out" / "predictions_2026-11-28.md"
if hashlib.sha256(f.read_bytes()).hexdigest() != SEALED:
    sys.exit("sealed file changed: its sha256 no longer matches the published one; not scoring")
today = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else date.today().isoformat())
start = pd.Timestamp("2026-11-29")
rows = [l.split(" | ") for l in f.read_text(encoding="utf-8").split("## B.")[1].splitlines() if l.startswith("| ") and not l.startswith("| buyer |")]
rad = pd.read_csv(EVID / "r2_radar.csv")
rad["contract"] = rad.lot_title.where(rad.lot_title.notna(), rad.title).astype(str)
out = []
for r in rows:
    buyer, country, contract, end, opened, close, award = (c.strip(" |") for c in r[:7])
    m = rad[(rad.url == award) & (rad.contract.str[:90].str.strip() == contract.strip())]
    cpv4 = str(m.cpv.iloc[0])[:4] if len(m) else ""
    hi = min(today, pd.Timestamp(close))
    hit = None
    if cpv4 and hi >= start:
        q = f'({buyer_q(buyer, award)}) AND form-type = competition AND publication-date >= {start:%Y%m%d} AND publication-date <= {hi:%Y%m%d}'
        ns = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100).get("notices", [])
        hit = min((p for p in ns if cpv4 in {c[:4] for c in p.get("classification-cpv", [])}), key=lambda p: p["publication-date"], default=None)
    out.append({"buyer": buyer, "contract": contract, "cpv4": cpv4, "closes": close, "settled": pd.Timestamp(close) <= today,
                "hit": bool(hit), "call_date": hit["publication-date"][:10] if hit else "", "call_url": ted_url(hit["publication-number"]) if hit else "", "award": award})
df = pd.DataFrame(out)
s = df[df.settled]
L = [f"# Scoreboard of the sealed predictions, as of {today.date()}", "",
     f"Sealed file sha256 checked: {SEALED}. Part B: {int(df.hit.sum())} of {len(df)} windows already have the buyer's same-class call "
     f"(published 29 Nov 2026 - {today.date()}); {len(s)} windows have closed, {int(s.hit.sum())} of them with a hit"
     + (f" ({s.hit.mean():.0%}; the rate stated in the sealed file is the 1 Sep replay, 20% against 6% placebo)" if len(s) else "") + ".",
     f"Rows with no CPV class found: {int((df.cpv4 == '').sum())}.", "",
     "| hit | buyer | contract | class | window closes | call date | call | award |", "|---|---|---|---|---|---|---|---|"]
L += [f"| {'yes' if x.hit else ('settled, no' if x.settled else 'open')} | {x.buyer} | {x.contract} | {x.cpv4} | {x.closes} | {x.call_date} | {x.call_url} | {x.award} |" for x in df.itertuples()]
o = ROOT / "out" / f"scoreboard_{today.date()}.md"
o.write_text("\n".join(L) + "\n", encoding="utf-8")
print(L[2])
