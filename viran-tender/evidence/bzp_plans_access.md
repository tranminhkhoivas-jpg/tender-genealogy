# BZP procurement plans: how to read them (keyless, checked 2026-11-28)

All endpoints are public GET calls on `https://ezamowienia.gov.pl/mo-board/api/v1`, no key or login. Found in the BZP web client's JavaScript (chunk `5-es2015.*.js` of `/mo-client-board/`).

- Contract notices with full text: `notice?NoticeType=ContractNotice&PublicationDateFrom=YYYY-MM-DD&PublicationDateTo=YYYY-MM-DD&PageSize=500`. The `htmlBody` field holds fields 2.8 (in the plan: Tak/Nie), 2.9 (plan number with version, e.g. `2026/BZP 00137646/07/P`) and 2.10 (plan line id and text).
- Latest version of a plan: `Board/Search?noticeNumber=2026/BZP 00137646&PageSize=50` (noticeType `TenderPlanNotice`, publicationDate of that version; htmlBody is empty for plans).
- All earlier versions: `Board/GetArchivalTenderPlanVersions?noticeNumber=2026/BZP 00137646/10/P` (pass the latest version number) returns the version numbers.
- A version as PDF: `Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP 00137646/01/P`. The PDF states its publication date ("Zamieszczony w Biuletynie Zamówień Publicznych w dniu 3.03.2026") and lists every planned purchase with its line id, subject, procedure, value in PLN and planned quarter ("I kw. 2026").
- Line ids change between versions (e.g. "Dostawa części do pojazdów" is line 2.2.4 in version 01 and 1.2.10 in version 07), so lines are matched by their text, not their id.
- Limits found while sampling (checked 2026-11-28): one `notice` answer holds at most 500 notices, sorted from PublicationDateFrom upward; `PageNumber` is ignored and the time part of PublicationDateTo too. A busy day (e.g. 2026-06-02, 643 notices) is cut at 500 unless paged with a cursor: the next request starts From the last publicationDate seen (`src/common.py` `bzp_day`).
- Plans and one buyer's notices: `Board/Search?NoticeType=TenderPlanNotice|ContractNotice&PublicationDateFrom=...&PublicationDateTo=...&OrganizationId=...&PageSize=10&PageNumber=n` pages correctly (PageSize at most 10) and returns noticeNumber, bzpNumber, organizationId, organizationName and publicationDate, without htmlBody (used by `src/p2_plan_forward.py`).
- Tender PDF: `Board/GetNoticePdf?noticeNumber=...` (each case in `p1_plan_cases.csv` links it).
- Not working: `notice?NoticeType=TenderPlanNotice` (rejected), `Board/GetNoticeHtmlBody` for plan numbers (not found).

Example traced by hand: 32 Baza Lotnictwa Taktycznego w Łasku, plan 2026/BZP 00137646. Version 01 (published 3 Mar 2026) holds "Dostawa części do pojazdów", 630,000 PLN, planned Q1 2026. The procedure that cites it (version 07, line 1.2.10) has result notice 2026/BZP 00430355 of 9 Sep 2026.
