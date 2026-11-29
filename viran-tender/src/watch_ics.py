"""Supplier calendar: every forecast of the sealed file as an .ics calendar (Outlook, Google, Apple import it).

Same rows and filters as src/predictions.py (open Polish plan lines with no call; open re-tender windows with no call).
Plan line: all-day event spanning its planned quarter. Window: all-day event on the day it closes (contract end - 3 months),
with an alarm 30 days before. Each event links the official source. Stdlib only.
Run: python src/watch_ics.py   ->  out/watchlist_2026-11-28.ics
"""
import pandas as pd
from common import EVID, ROOT

DAY = "2026-11-28"
pl = pd.read_csv(EVID / "p2_open_plan_lines.csv")
pl = pl[pl.tendered != True]  # noqa: E712  same filter as predictions.py
r2 = pd.read_csv(EVID / "r2c_live_check_cases.csv")
r2 = r2[(r2.hit != True) & r2.ted_error.isna()]  # noqa: E712
esc = lambda s: str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", " ").replace("\n", " ")
d8 = lambda t: pd.Timestamp(t).strftime("%Y%m%d")


def ev(uid, start, end, title, desc, url, alarm=False):
    # ponytail: no line folding (RFC 5545 asks for 75-octet lines; Outlook, Google and Apple all accept long lines)
    return ["BEGIN:VEVENT", f"UID:{uid}@tender-genealogy", f"DTSTAMP:{d8(DAY)}T000000Z", f"DTSTART;VALUE=DATE:{d8(start)}",
            f"DTEND;VALUE=DATE:{d8(end)}", f"SUMMARY:{esc(title)}", f"DESCRIPTION:{esc(desc)}", f"URL:{url}"] \
        + (["BEGIN:VALARM", "TRIGGER:-P30D", "ACTION:DISPLAY", f"DESCRIPTION:{esc(title)}", "END:VALARM"] if alarm else []) + ["END:VEVENT"]


L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Tender Genealogy//watchlist//EN", f"X-WR-CALNAME:Tender Genealogy watchlist {DAY}"]
for i, x in enumerate(pl.itertuples()):
    q0 = pd.Period(x.planned_q.replace("-", ""), freq="Q")
    L += ev(f"pl{i}", q0.start_time, (q0 + 1).start_time, f"Planned tender: {x.buyer} - {str(x.subject)[:80]}",
            f"Plan line {x.line_id}, PLN {x.value_pln:,.0f}, planned for {x.planned_q}, no call yet on {DAY}. Prepare the bid; ask for a market consultation. Plan: {x.plan_url}",
            x.plan_url)
for i, x in enumerate(r2.itertuples()):
    close = pd.Timestamp(x.contract_end) - pd.DateOffset(months=3)
    L += ev(f"r2{i}", close, close + pd.Timedelta(days=1), f"Re-tender window closes: {x.buyer} ({x.country})",
            f"Contract '{str(x.contract)[:100]}' ends {x.contract_end}; window opened {x.window_open}; no same-class call on TED by {DAY}. Likely buyer of this class again. Award: {x.award_url}",
            x.award_url, alarm=True)
L.append("END:VCALENDAR")
out = ROOT / "out" / f"watchlist_{DAY}.ics"
out.write_text("\r\n".join(L) + "\r\n", encoding="utf-8", newline="")  # newline="": keep CRLF as is on Windows
n = sum(l == "BEGIN:VEVENT" for l in L)
assert n == len(pl) + len(r2), (n, len(pl), len(r2))
raw = out.read_bytes()  # self-check: CRLF only (a stray CR breaks import), every BEGIN closed, every event ends after it starts
assert raw.count(b"\r") == raw.count(b"\n") == raw.count(b"\r\n"), "line ends"
assert all(L.count(f"BEGIN:{k}") == L.count(f"END:{k}") for k in ("VCALENDAR", "VEVENT", "VALARM"))
day = lambda k: [l[-8:] for l in L if l.startswith(k)]
assert len(day("DTSTART")) == n and all(e > s for s, e in zip(day("DTSTART"), day("DTEND"))), "event dates"
print("watchlist ->", out, f"({len(pl)} plan lines, {len(r2)} windows)")
