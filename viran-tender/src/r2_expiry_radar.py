"""Rule R2 - Contract expiry radar (forward-looking).

Rule (explicit): a public contract with a published end date E (lots.contract_end, or
TED duration_end + max renewals) must be re-tendered before E unless extended. The
call is expected in the window [E - 12 months, E - 3 months]. Priority goes up when
the incumbent won with a single bid (tenders_received = 1: no competition, buyer
may want more) and when the value is large.
Output: evidence/r2_radar.csv (recurring contracts, >= 12 months, whose window is still open
or opens before 2028-06-30).
"""
import json
import pandas as pd
from common import db, EVID

TODAY = pd.Timestamp("2026-11-28")
con = db()
df = con.sql("""
  select n.tender_id, n.notice_ref, n.published_at, n.country, n.buyer_name, n.title, n.url,
         n.cpv_codes[1] cpv, l.lot_ref, l.title lot_title, l.value lot_value, l.currency,
         l.contract_start, l.contract_end,
         json_extract_string(n.ted_fields, '$.renewal_max[0]') renewal_max,
         list_filter(n.awards, lambda a: a.lot_ref = l.lot_ref or l.lot_ref is null) aw
  from n, unnest(lots) u(l)
  where n.notice_type = 'award' and l.contract_end is not null
  order by n.url, l.contract_end, l.lot_ref nulls first, l.title, l.value  -- fixed order: dedupe below keeps the first row, so runs must agree
""").df()
df["contract_end"] = pd.to_datetime(df.contract_end)
df["window_open"] = df.contract_end - pd.DateOffset(months=12)
df["window_close"] = df.contract_end - pd.DateOffset(months=3)
ok = lambda v: v is not None and v is not pd.NA and not (isinstance(v, float) and pd.isna(v))
aws = df.aw.apply(lambda a: list(a) if ok(a) else [])
df["incumbent"] = aws.apply(lambda a: "; ".join(sorted({x["company"] for x in a if ok(x["company"])})))
df["bids"] = aws.apply(lambda a: min([x["tenders_received"] for x in a if ok(x["tenders_received"])], default=None))
df["single_bid"] = df.bids == 1
df["renewable"] = df.renewal_max.fillna("0").astype(str).str.isdigit() & (df.renewal_max.fillna("0").astype(str) != "0")
# Recurring contracts only: a contract shorter than 12 months (from its start, else the
# award date) is a delivery deadline of a one-off purchase, not a contract that gets
# re-tendered, and its window would open before the contract existed.
pub = pd.to_datetime(df.published_at, utc=True).dt.tz_localize(None).astype("datetime64[us]")
start = pd.to_datetime(df.contract_start, errors="coerce", utc=True).dt.tz_localize(None).astype("datetime64[us]").fillna(pub)
df["duration_days"] = (df.contract_end.dt.tz_localize(None).astype("datetime64[us]") - start).dt.days
n_all = len(df)
df = df[df.duration_days >= 365]
n_recurring = len(df)
# same notice + same end date = one re-tender event (lots, form-heading rows and
# multi-vendor framework rows count once)
df = df.drop_duplicates(["url", "contract_end"])
# the same lot awarded to several vendors (ends days apart), or the same framework
# re-announced in later award notices, is one re-tender event: keep the earliest end
df["lot_key"] = df.lot_title.fillna(df.title)
df = df.sort_values("contract_end", kind="stable").drop_duplicates(["url", "lot_key"]).drop_duplicates(["buyer_name", "lot_key", "contract_end"])
# an outsider can only act once the award is public: window never opens before that
df["window_open"] = df.window_open.where(df.window_open >= pub.loc[df.index].dt.normalize(), pub.loc[df.index].dt.normalize())
df["status"] = (df.window_open <= TODAY).map({True: "open now", False: "upcoming"})
sel = df[(df.window_close >= TODAY) & (df.window_open < pd.Timestamp("2028-06-30"))].copy()
sel["priority"] = sel.single_bid.astype(int) * 2 + (~sel.renewable).astype(int) + (sel.lot_value.fillna(0) > 1e6).astype(int)
cols = ["priority", "status", "duration_days", "country", "buyer_name", "title", "lot_title", "cpv", "lot_value", "currency", "incumbent", "bids",
        "single_bid", "renewable", "contract_end", "window_open", "window_close", "published_at", "url"]
sel = sel.sort_values(["priority", "window_close"], ascending=[False, True])[cols]
sel.to_csv(EVID / "r2_radar.csv", index=False, encoding="utf-8")
# ledger.py: windows that closed between 1 Jun 2026 and today, so the time-machine replay is not limited to windows still open
cl = df[(df.window_close >= pd.Timestamp("2026-06-01")) & (df.window_close < TODAY)].sort_values(["window_close", "buyer_name"], kind="stable")
cl[[c for c in cols if c != "priority"]].to_csv(EVID / "r2_closed_since_jun.csv", index=False, encoding="utf-8")
s = {"rule": "R2_EXPIRY: contract end E -> new call expected in [E-12m, E-3m]",
     "awards_with_end": n_all, "recurring_12m_plus": n_recurring, "after_dedupe": int(len(df)),
     "dropped_window_closed": int((df.window_close < TODAY).sum()), "open_now": int((sel.status == "open now").sum()), "radar_rows": int(len(sel)),
     "single_bid_rows": int(sel.single_bid.sum()), "window_open_by_2027_06": int((sel.window_open < "2027-07-01").sum())}
(EVID / "r2_radar_summary.json").write_text(json.dumps(s, indent=1), encoding="utf-8")
print(s)
