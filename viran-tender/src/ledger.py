"""Time-machine ledger (senior review 7): what "check us in three months" looked like last time.

Replays the sealed-predictions rules as if today were an earlier date D, using only what was visible on D, then scores
those forecasts against what is known on 28 Nov 2026. Same rules as src/predictions.py, no network, no LLM.
- A (Poland, P2): lines of the buyers' first 2026 plans (all published Jan-Feb 2026, so visible on D) with no citing BZP
  call by D. Hit: a call citing the line published after D, by 27 Nov 2026 (P2's last day). No placebo: the call names
  the line, so a hit cannot be a coincidence of buyer activity.
- B (R2 live windows): windows open on D (window_open <= D) whose buyer had no same-class TED call by D. Hit: the first
  such call published after D, by 28 Nov. Placebo: the same windows checked against another window's class (as r2c).
  r2c holds the windows still open on 28 Nov; the windows that closed between 1 Jun and today
  (evidence/r2_closed_since_jun.csv, from r2_expiry_radar.py) are asked on TED here the same way (cached), with the hit
  deadline = their own window close. So no forecast made on D is left out.
Output: evidence/ledger_replay.json, out/ledger_<D>_scored.md (every forecast, hits with both dates and URLs)
Run: python src/ledger.py
"""
import json, random
import pandas as pd
from common import EVID, ROOT, ted_search, ted_url, buyer_q

END_A, END_B = pd.Timestamp("2026-11-27"), pd.Timestamp("2026-11-28")
DATES = ["2026-06-01", "2026-09-01"]
pl = pd.read_csv(EVID / "p2_plan_lines.csv")
pl["td"], pl["pd"] = pd.to_datetime(pl.tender_date, errors="coerce"), pd.to_datetime(pl.plan_date, errors="coerce")
r2 = pd.read_csv(EVID / "r2c_live_check_cases.csv")
r2 = r2[r2.ted_error.isna()].copy()
r2["end"] = END_B
cl, rows, cp = pd.read_csv(EVID / "r2_closed_since_jun.csv"), [], []
for x in cl.itertuples():  # same query and hit rule as r2c_live_check.py, up to the window's own close
    q = (f'({buyer_q(x.buyer_name, x.url)}) AND form-type = competition AND '
         f"publication-date >= {pd.Timestamp(x.window_open):%Y%m%d} AND publication-date <= {pd.Timestamp(x.window_close):%Y%m%d}")
    res = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100)
    ns = [p for p in res.get("notices", []) if p["publication-date"][:10] > str(x.published_at)[:10]]
    cp.append((ns, str(x.cpv)[:4]))
    m = sorted((p for p in ns if str(x.cpv)[:4] in {c[:4] for c in p.get("classification-cpv", [])}), key=lambda p: p["publication-date"])
    rows.append({"buyer": x.buyer_name, "country": x.country, "contract": x.lot_title if isinstance(x.lot_title, str) else x.title,
                 "contract_end": x.contract_end, "window_open": x.window_open, "award_url": x.url, "ted_error": res.get("error"),
                 "first_call_date": m[0]["publication-date"][:10] if m else "", "call_url": ted_url(m[0]["publication-number"]) if m else "",
                 "end": pd.Timestamp(x.window_close)})
sh = [c for _, c in cp]; random.Random(7).shuffle(sh)  # placebo as r2c: another window's class
for row, (ns, _), pc in zip(rows, cp, sh):
    row["placebo_first_date"] = min((p["publication-date"][:10] for p in ns if pc in {c[:4] for c in p.get("classification-cpv", [])}), default="")
cl = pd.DataFrame(rows)
cl = cl[cl.ted_error.isna()]
r2 = pd.concat([r2, cl], ignore_index=True)
for c in ["window_open", "first_call_date", "placebo_first_date"]:
    r2[c] = pd.to_datetime(r2[c], errors="coerce")
out, md = {"rule": "ledger: forecasts the rules made on date D from data visible on D, scored on 28 Nov 2026", "by_date": {}}, {}
for d in DATES:
    D = pd.Timestamp(d)
    a = pl[(pl.pd <= D) & ~(pl.td <= D)].copy()
    a["hit"] = (a.td > D) & (a.td <= END_A)
    b = r2[(r2.window_open <= D) & ~(r2.first_call_date <= D)].copy()
    b["hit"] = (b.first_call_date > D) & (b.first_call_date <= b.end)
    bp = r2[(r2.window_open <= D) & ~(r2.placebo_first_date <= D)]
    out["by_date"][d] = {
        "A_plan_lines": {"forecasts": len(a), "came_true": int(a.hit.sum()), "share": round(a.hit.mean(), 3), "days": (END_A - D).days,
                         "planned_q4_2026": {"forecasts": int((q4 := a[a.planned_q == "2026-Q4"]).shape[0]), "came_true": int(q4.hit.sum()), "share": round(q4.hit.mean(), 3) if len(q4) else None}},  # self-attack: the sealed file lists only Q4-planned lines
        "B_windows": {"forecasts": len(b), "came_true": int(b.hit.sum()), "share": round(b.hit.mean(), 3), "days": (END_B - D).days,
                      "closed_windows_included": int((b.end < END_B).sum()), "placebo_forecasts": len(bp), "placebo_came_true": int(((bp.placebo_first_date > D) & (bp.placebo_first_date <= bp.end)).sum()),
                      "placebo_share": round(((bp.placebo_first_date > D) & (bp.placebo_first_date <= bp.end)).mean(), 3)}}
    L = [f"# Ledger: forecasts as of {d}, scored on 28 Nov 2026", "",
         f"Made by `src/ledger.py` from evidence on disk, using only what was visible on {d}. Same rules as today's sealed file.", "",
         f"## A. Polish plan lines with no call on {d}: {int(a.hit.sum())} of {len(a)} got a citing call by 27 Nov (the last day of the Polish notice data; a call on 28 Nov is not seen, so this can only undercount)", "",
         f"Lines planned for Q4 2026 (the only kind in the sealed file): {out['by_date'][d]['A_plan_lines']['planned_q4_2026']['came_true']} of {out['by_date'][d]['A_plan_lines']['planned_q4_2026']['forecasts']}.", "",
         "| came true | buyer | line | subject | call date | plan | call |", "|---|---|---|---|---|---|---|"]
    L += [f"| {'yes' if x.hit else 'no'} | {x.buyer} | {x.line_id} | {' '.join(str(x.subject).split())[:70]} | {x.tender_date if x.hit else ''} | {x.plan_url} | {x.tender_url if x.hit else ''} |"
          for x in a.sort_values(["hit", "td"], ascending=[False, True]).itertuples()]
    L += ["", f"## B. Open re-tender windows with no same-class call on {d}: {int(b.hit.sum())} of {len(b)} got one before the window closed or by 28 Nov "
          f"(placebo {out['by_date'][d]['B_windows']['placebo_share']:.0%})", "",
          "A hit means the same buyer published a call in the same 4-digit CPV class, which is not always the same object: e.g. Helsinki's psychiatric hospital beds "
          "(award 546865-2026) were followed by a nurse-call system call (614591-2026), both in class 3319. The placebo above measures how often a buyer's calls "
          "fall in a class by chance; the claim is \"this buyer buys in this class again in the window\", as in the sealed file.", "",
          "| came true | buyer | country | contract | window opened | first call | award | call (closest title) |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {'yes' if x.hit else 'no'} | {x.buyer} | {x.country} | {' '.join(str(x.contract).split())[:70]} | {x.window_open.date()} | {x.first_call_date.date() if x.hit else ''} | {x.award_url} | {x.call_url if x.hit else ''} |"
          for x in b.sort_values(["hit", "first_call_date"], ascending=[False, True]).itertuples()]
    (ROOT / "out" / f"ledger_{d}_scored.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(EVID / "ledger_replay.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out["by_date"]))
