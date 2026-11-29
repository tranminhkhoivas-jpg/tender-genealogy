"""Rule R1 - Prior information notice (PIN / market consultation) -> call for tenders.

Rule (explicit): a prior_info notice from buyer B with CPV class C is a signal that B
will publish a call with CPV class C within 18 months. Linked either by the same
tender_id (declared link) or, when the portal did not link them, by
same buyer_id + shared 4-digit CPV + >=2 shared title words (inferred link).
Output: evidence/r1_pin_cases.csv (one row per signal->tender pair, dated, with URLs)
and evidence/r1_pin_summary.json.
"""
import json
import pandas as pd
from common import db, EVID, words

con = db()
rows = con.sql("""
  select tender_id, notice_ref, notice_type, published_at, country, buyer_id, buyer_name,
         title, cpv_codes, url, value, currency,
         json_extract_string(ted_fields, '$.notice_subtype') subtype
  from n where notice_type in ('prior_info','competition') and published_at is not null
""").df()
# Not early warnings: TED prior_info subtypes 25-28 are voluntary ex-ante transparency /
# direct-award notices; titles with restart / option / cancellation words are the same
# procurement again, not a new purchase announced in advance.
RESTART = r"(?i)uudelleenk|restart|relaunch|re-launch|keskeyt|cancel|annul|peruttu"
NOT_PIN = RESTART + r"|optio|option|veat|ex[- ]ante|suorahankin|direct award"
t = rows.title.fillna("")
is_pin = rows.notice_type == "prior_info"
bad = is_pin & (rows.subtype.isin(["25", "26", "27", "28"]) | t.str.contains(NOT_PIN))
bad |= ~is_pin & t.str.contains(RESTART)
dropped = {"prior_info_dropped": int((bad & (rows.notice_type == "prior_info")).sum()),
           "competition_dropped": int((bad & (rows.notice_type == "competition")).sum())}
rows = rows[~bad]
rows["cpv4"] = rows.cpv_codes.apply(lambda c: {x[:4] for x in (c if c is not None else [])})
rows["w"] = rows.title.apply(words)
pins, calls = rows[rows.notice_type == "prior_info"], rows[rows.notice_type == "competition"]

cases = []
# declared links
for tid, g in rows.groupby("tender_id"):
    p, c = g[g.notice_type == "prior_info"], g[g.notice_type == "competition"]
    if len(p) and len(c):
        p0, c0 = p.sort_values("published_at").iloc[0], c.sort_values("published_at").iloc[0]
        if p0.published_at < c0.published_at:
            cases.append((p0, c0, "declared (same tender_id)"))
seen = {(a.notice_ref, b.notice_ref) for a, b, _ in cases}
# inferred links
calls_by_buyer = {b: g for b, g in calls.groupby("buyer_id")}
for _, p in pins.iterrows():
    g = calls_by_buyer.get(p.buyer_id)
    if g is None or not p.cpv4:
        continue
    best = None
    for _, c in g.iterrows():
        lag = (c.published_at - p.published_at).days
        if 0 < lag <= 548 and p.cpv4 & c.cpv4 and len(p.w & c.w) >= 2 and c.tender_id != p.tender_id:
            if best is None or c.published_at < best.published_at:
                best = c
    if best is not None and (p.notice_ref, best.notice_ref) not in seen:
        cases.append((p, best, "inferred (buyer+CPV+title)"))

out = pd.DataFrame([{
    "rule": "R1_PIN",
    "link": how,
    "country": c.country,
    "buyer": c.buyer_name,
    "signal_date": p.published_at.date().isoformat(),
    "signal_title": p.title,
    "signal_url": p.url,
    "tender_date": c.published_at.date().isoformat(),
    "tender_title": c.title,
    "tender_url": c.url,
    "lead_days": (c.published_at - p.published_at).days,
    "tender_value": c.value, "currency": c.currency,
} for p, c, how in cases]).sort_values("lead_days", ascending=False)
out.to_csv(EVID / "r1_pin_cases.csv", index=False, encoding="utf-8")

summary = {
    "rule": "R1_PIN: prior_info notice -> call for tenders within 18 months",
    "pins_total": int(len(pins)),
    "filtered_out_not_early_warning": dropped,
    "pairs": int(len(out)),
    "pairs_declared": int((out.link.str.startswith("declared")).sum()),
    "pairs_inferred": int((out.link.str.startswith("inferred")).sum()),
    "pins_followed_by_call_share": round(out.signal_url.nunique() / max(len(pins), 1), 3),
    "lead_days_median": float(out.lead_days.median()),
    "lead_days_p25": float(out.lead_days.quantile(.25)),
    "lead_days_p75": float(out.lead_days.quantile(.75)),
    "calls_total": int(len(calls)),
    "calls_with_pin_share": round(out.tender_url.nunique() / max(len(calls), 1), 3),
    "by_country": out.groupby("country").lead_days.agg(["count", "median"]).sort_values("count", ascending=False).head(12).reset_index().to_dict("records"),
}
(EVID / "r1_pin_summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in summary.items() if k != "by_country"}, indent=1))
