"""R2 time placebo (atenos flaw-suspicion r2-placebo-class-base-rate): does the same buyer call the same CPV4 class anyway?

For each r2b backtest case, the same buyer's competition calls in the same 4-digit CPV class are counted in two windows of equal
length: the real re-tender window [E-12m, E-3m] and the same window one year earlier [E-24m, E-15m]. Only contracts that had
already started by E-24m are kept, so the earlier window lies inside the running contract (no need to re-tender that object),
and calls published on or before the award notice are ignored (that is the procedure that led to the contract).
If the real window's rate is not well above the earlier window's, R2 only measures "buyers keep buying what they buy".
Output: evidence/r2d_time_placebo.json, evidence/r2d_time_placebo_cases.csv
"""
import json, re
import pandas as pd
from common import ted_search, buyer_q, words, EVID
GW = EVID / "title_generic_words.json"  # same object-word rule as r2b tight / M14
GENERIC = set(json.loads(GW.read_text(encoding="utf-8"))) if GW.exists() else set()
core = lambda t: words(str(t).split(" – ")[-1]) - GENERIC
title = lambda p: next(iter((p.get("notice-title") or {}).values()), "")

day = lambda s: pd.Timestamp(str(s)[:10])
cases = pd.read_csv(EVID / "r2b_backtest_cases.csv")
rows = []
for x in cases.itertuples():
    n = re.search(r"(\d+-\d{4})", x.award_url).group(1)
    a = (ted_search(f"publication-number = {n}", ["publication-number", "publication-date", "classification-cpv",
                    "contract-duration-start-date-lot"], limit=1).get("notices") or [{}])[0]
    starts = [day(s) for s in a.get("contract-duration-start-date-lot") or []]
    E = pd.Timestamp(x.contract_end)
    if not starts or not a.get("publication-date") or min(starts) > E - pd.DateOffset(months=24):
        continue
    pub, cpv4 = day(a["publication-date"]), {c[:4] for c in a.get("classification-cpv", [])}
    tw = core(x.old_contract) - words(x.buyer)
    def hit(lo, hi):
        q = (f'({buyer_q(x.buyer, x.award_url)}) AND form-type = competition AND '
             f"publication-date >= {lo:%Y%m%d} AND publication-date <= {hi:%Y%m%d}")
        res = ted_search(q, ["publication-number", "publication-date", "classification-cpv", "notice-title"], limit=100)
        if res.get("error"):
            return None
        m = [p for p in res.get("notices", []) if day(p["publication-date"]) > pub and {c[:4] for c in p.get("classification-cpv", [])} & cpv4]
        return bool(m), any(len((core(title(p)) - words(x.buyer)) & tw) >= 2 for p in m)  # (class level, object level)
    real = hit(E - pd.DateOffset(months=12), E - pd.DateOffset(months=3))
    early = hit(E - pd.DateOffset(months=24), E - pd.DateOffset(months=15))
    if real is None or early is None:
        continue
    rows.append({"buyer": x.buyer, "award_url": x.award_url, "contract_start": min(starts).date(), "contract_end": E.date(),
                 "hit_real_window": real[0], "hit_year_earlier": early[0], "tight_real_window": real[1], "tight_year_earlier": early[1]})
df = pd.DataFrame(rows)
df.to_csv(EVID / "r2d_time_placebo_cases.csv", index=False, encoding="utf-8")
out = {"rule": "same buyer, same CPV4 competition call: real re-tender window [E-12m,E-3m] vs same-length window one year earlier [E-24m,E-15m], "
               "contracts started by E-24m, calls after the award notice only",
       "cases": len(df), "of_backtest_cases": len(cases), "hit_real_window": round(df.hit_real_window.mean(), 3),
       "hit_year_earlier": round(df.hit_year_earlier.mean(), 3),
       "tight_real_window": round(df.tight_real_window.mean(), 3), "tight_year_earlier": round(df.tight_year_earlier.mean(), 3),
       "real_only": int((df.hit_real_window & ~df.hit_year_earlier).sum()), "earlier_only": int((~df.hit_real_window & df.hit_year_earlier).sum())}
(EVID / "r2d_time_placebo.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out))
