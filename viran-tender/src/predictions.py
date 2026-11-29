"""Sealed predictions: every dated forecast the rules make today, in one file, with the backtest rate that applies.

The file is written once (no overwrite without --force) and its sha256 goes into WRITEUP.md and HUB.md, so anyone can
check later that the list was not edited after the fact: "check us in three months".
- A: open Polish plan lines (P2, evidence/p2_open_plan_lines.csv): lines planned for Q4 2026 with no call citing them yet.
- B: open re-tender windows (R2 live check, evidence/r2c_live_check_cases.csv): windows open now where the buyer has
  no same-class call on TED yet.
Run: python src/predictions.py   -> out/predictions_2026-11-28.md, prints its sha256
"""
import hashlib, json, sys
import pandas as pd
from common import EVID, ROOT

DAY = "2026-11-28"
OUT = ROOT / "out" / f"predictions_{DAY}.md"
if OUT.exists() and "--force" not in sys.argv:
    sys.exit(f"{OUT.name} exists (sealed); sha256 {hashlib.sha256(OUT.read_bytes()).hexdigest()}")
J = lambda f: json.loads((EVID / f).read_text(encoding="utf-8"))
p2, r2b = J("p2_plan_forward.json"), J("r2b_backtest.json")
lg = J("ledger_replay.json")["by_date"]["2026-09-01"]  # src/ledger.py: same rules replayed as of 1 Sep 2026
la, lb = lg["A_plan_lines"], lg["B_windows"]
pl = pd.read_csv(EVID / "p2_open_plan_lines.csv")
pl = pl[pl.tendered != True]  # noqa: E712  (column holds booleans)
r2 = pd.read_csv(EVID / "r2c_live_check_cases.csv")
r2 = r2[(r2.hit != True) & r2.ted_error.isna()].sort_values(["contract_end", "buyer"])  # noqa: E712
L = [f"# Tender Genealogy: sealed predictions of {DAY}",
     "", "Written once by `src/predictions.py`; its sha256 is printed in WRITEUP.md and HUB.md. Each line is a forecast that a tender "
     "which does not exist today will be published, with the rule and its measured rate. Judge us on the share that comes true, "
     "not on any single line.", "",
     f"## A. Polish plan lines planned for Q4 2026 with no call yet ({len(pl)})", "",
     f"Forecast: a BZP call of the same buyer citing this plan line by 31 Mar 2027. Rate that applies (time-machine ledger, "
     f"`src/ledger.py`): the same rule run as of 1 Sep 2026 listed {la['forecasts']} plan lines with no call yet; "
     f"{la['came_true']} ({la['share']:.0%}) got a citing call in the next {la['days']} days (`out/ledger_2026-09-01_scored.md`). "
     f"Earlier context: of plan lines whose planned quarter "
     f"is over, {p2['share_quarter_over_tendered']:.0%} already had such a call ({p2['lines_quarter_over']} lines; Q3 lines, the closest horizon to the "
     f"three months given here, {p2['share_tendered_by_planned_q']['2026-Q3']['tendered']:.0%} of {p2['share_tendered_by_planned_q']['2026-Q3']['n']}; small samples, wide interval; "
     f"`evidence/p2_plan_forward.json`). The set is only lines whose plan states a quarter ({p2['share_planned_quarter_known']:.0%} of the "
     f"{p2['lines']} lines read in {p2['plans_read']} random plans), so it is a sample of the open plan lines, not all of them. Plan lines can also be "
     f"dropped or merged by the buyer; a call that cites another line for the same purchase counts as a miss here.", "",
     "| buyer | line | subject | planned | value PLN | plan |", "|---|---|---|---|---|---|"]
L += [f"| {x.buyer} | {x.line_id} | {str(x.subject)[:90]} | {x.planned_q} | {x.value_pln:,.0f} | {x.plan_url} |" for x in pl.itertuples()]
L += ["", f"## B. Re-tender windows open now with no same-class call of the buyer on TED ({len(r2)})", "",
      f"Forecast: a call of the same buyer in the same 4-digit CPV class before the window closes (contract end - 3 months). "
      f"Rate that applies (time-machine ledger, `src/ledger.py`): the same rule run as of 1 Sep 2026 listed {lb['forecasts']} open windows "
      f"with no call yet; {lb['came_true']} ({lb['share']:.0%}) got the call in the next {lb['days']} days, against {lb['placebo_share']:.0%} placebo "
      f"(`out/ledger_2026-09-01_scored.md`; small sample; windows that closed since 1 Sep are scored up to their own close). For context, the full "
      f"TED backtest is {r2b['hit_strict']:.0%} against {r2b['placebo_strict']:.0%} placebo (`evidence/r2b_backtest.json`), but these windows "
      f"are the ones still without a call weeks after opening (the other {int((pd.read_csv(EVID / 'r2c_live_check_cases.csv').hit == True).sum())} already have one), so the leftover rate is the one to judge by.", "",
      "| buyer | country | contract | contract ends | window opened | window closes (settles) | award notice |", "|---|---|---|---|---|---|---|"]
L += [f"| {x.buyer} | {x.country} | {str(x.contract)[:90]} | {x.contract_end} | {x.window_open} | {(pd.Timestamp(x.contract_end) - pd.DateOffset(months=3)).date()} | {x.award_url} |" for x in r2.itertuples()]
OUT.write_text("\n".join(L) + "\n", encoding="utf-8")
print(f"{OUT.name}: {len(pl)} plan lines, {len(r2)} windows; sha256 {hashlib.sha256(OUT.read_bytes()).hexdigest()}")
