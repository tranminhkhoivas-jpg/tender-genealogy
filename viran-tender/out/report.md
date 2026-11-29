# Win before the tender drops: signal rulebook (team milk)

Every number below comes from a file in `viran-tender/evidence/`; every case has the URL of the signal and of the tender.

## Key results

- **How many tenders can be seen coming (genealogy, recall):** of 300 random 2026 TED calls, 19% had a prior information notice; with the buyer's expiring contract and failed tender as ancestors, 31% had a public ancestor (placebo 21%), 20% at least 90 days before the call. For Polish national calls the plan line covers 80%.
- **The official warning is late too:** in the Viran dataset's 351 PIN -> call pairs the PIN came a median 71 days ahead.
- **Contract expiry flags who is likely to buy again:** 60% of 151 ended TED contracts were followed by a same-buyer, same-class call in the R2 window, vs 16% placebo; but the same buyers bought that class just as often a year earlier (time placebo, R2 card), so the end date is a guide, not a proven trigger. Radar on 28 Nov 2026: 720 contracts, 144 windows open now.
- **Live forward check:** 47 of the 144 windows open on 28 Nov 2026 (33%) already have the same buyer's same-class call on TED, vs 10% placebo, after a median 62 days.
- **Tenders cite their own origins:** 479 quoted, dated triggers 30 days to 10 years before the tender (median 590 days), grouped by the LLM into 16 rule cards without hand-written rules.
- **A miner card checked on TED:** a tender that ends with no winner is followed by the same buyer's call for the same object within 180 days in 36% of 259 cases, vs 17% after a successful award and 2% placebo.
- **Tenders name their parent record (Poland, Italy):** 80% of 4,876 BZP calls cite a line of the buyer's public procurement plan; in 150 random cases that line was public a median 49 days before the call (33% at 90+ days, 29% under 14 days); 61% were already in the plan's first version, a median 84 days ahead. Same rule in Italy: 30% of Italian tenders with documents cite a CUP project code, registered a median 514 days before the tender.
- **One trigger, several tenders:** 11 chains where the same funding or decision reference was quoted by 2+ tenders of one buyer.
- **Time machine (did the forecasts work last time?):** the same rules run as of 1 Sep 2026, on data public then, listed 205 Polish plan lines and 55 re-tender windows with no call yet; 69 (34%) and 11 (20%) got their call by 28 Nov 2026, against 6% placebo for the windows. Replayed from 1 Jun 2026 instead (about six months): 49% of 269 plan lines and 36% of 28 windows, against 8% placebo. These are the rates the sealed forecast file `out/predictions_2026-11-28.md` states. Every forecast scored with URLs: `out/ledger_2026-09-01_scored.md` (`src/ledger.py`).
- **Supplier use:** `python src/supplier_brief.py <CPV> <countries>` turns all of this into one supplier's watchlist.

**What a supplier does with each signal**

| Signal | What is public | Lead | What the supplier does |
|---|---|---|---|
| Polish plan line (P1, P2) | purchase, value, planned quarter | median 49 days before the call | prepare the bid; ask for a market consultation |
| Italian project code (P3, P4) | project, buyer, budget | on OpenCUP's public list a median 207 days before the first contract | get known to the buyer before the direct award |
| Failed tender (M14) | the buyer's call ended with no winner | relaunch within 180 days in 36% | have the offer ready for the relaunch |
| Expiring contract (R2) | end date, incumbent, value | re-tender window E-12 to E-3 months | list of buyers likely to buy this class again (60% vs 16% placebo in the backtest); contact early |

## Genealogy: how many tenders had a public ancestor? (recall)
- **Method (`g1_genealogy.py`):** the same 300 random 2026 TED calls as the PIN check; for each, TED is asked for the buyer's result notices (same name or buyer identifier) before the call. Ancestors: a prior information notice (as in R1b); an expiring contract of the buyer in the same 4-digit CPV class that ran 12+ months and ends 3-12 months after the call (the call sits in its R2 window); a no-winner result for the same object in the 180 days before (M14). Placebo: the same notices checked against another call's CPV class and title words.
- **Result:** PIN alone 19%; expiring contract 9% (placebo 3%; with the same object in the title 1%; without division-level classes 7% vs 1%); failed tender 7% (placebo 0%). Any ancestor: 31% vs 21% placebo (the PIN share is in both); beyond the PIN, the new rules add 12% against 2% placebo. 20% of all calls had a signal public 90+ days before (placebo 15%), 8% 365+ days (an expiring contract counts from its re-tender window opening, end - 12 months, not from its award).
- **Long leads are mostly PINs:** 22 of the 25 calls with a 365+ day lead have only a PIN, searched up to 18 months back, so some may announce an earlier cycle.
- **Honest limit:** most calls have no ancestor these rules can see; the quoted triggers inside tender documents (the angle miner) and the Polish plan lines cover other calls but need documents or national data. 40 of 300 buyers hit TED's 100-notice answer cap, so their ancestors are undercounted.
- **Any tender's family tree:** `python src/g1_genealogy.py <TED publication number>` prints the call and its dated ancestors with URLs. Cases: `evidence/g1_cases.csv`.

  - [Poland – Medical consumables – Dostawa sprzętu medycznego jednorazowego specjalistycznego,](https://ted.europa.eu/en/notice/-/detail/582413-2026) (2026-08-24) <- 2025-12-11 expiring contract (same object): Poland – Operating theatre devices and instruments – "Akcesoria zużywalne do urz https://ted.europa.eu/en/notice/-/detail/601241-2024
  - [Poland – Passenger cars – Dostawa samochodów w policyjnej oznakowanej wersji Patrolowy o n](https://ted.europa.eu/en/notice/-/detail/366330-2026) (2026-05-28) <- 2025-12-19 expiring contract (same object): Poland – Passenger cars – Dostawa samochodów w policyjnej oznakowanej wersji Pat https://ted.europa.eu/en/notice/-/detail/532691-2025

## Why prior information notices are not enough

- Inside the Viran dataset only 2.2% of 13261 calls have a linked prior information notice (PIN). That is a lower bound: the dataset's TED history starts Dec 2025 and portals often do not link notices.
- Fair check against TED's full history (`r1b_pin_rate_ted.py`): of 300 random 2026 TED calls, 19% had a matching PIN from the same buyer in the 18 months before (same CPV class + 2 title words; 20% on CPV class alone), although 40% of those buyers published some PIN.
- Where a PIN existed it came a median 71 days earlier (p25 47, p75 115); 351 dated pairs.
- So about 80% of calls come with no matching official early warning, and the ones that do give only about 2-3 months. The rest of this rulebook finds earlier signals.

## Rule cards

### R1 - Prior information notice -> call (baseline)
- **Rule:** buyer B publishes a PIN / market consultation with CPV class C -> expect B's call with class C within 18 months.
- **Source:** TED and national portals (`notice_type = prior_info`). **Linking:** same procedure id, else same buyer + 4-digit CPV + 2 shared title words.
- **Not counted as early warnings:** 346 prior_info notices that are direct-award / ex-ante transparency notices (TED subtypes 25-28) or option exercises, and calls that are restarts or cancellations of the same procurement.
- **Measured:** 351 pairs, median lead 71 days.
- **Supplier play:** answer the market consultation; this is the one moment the buyer openly asks suppliers how to write the spec.

| signal date | signal | tender date | tender | lead days |
|---|---|---|---|---|
| 2020-01-31 | [Pensionsversicherungsanstalt - Eigene Einrichtungen (SKA-RZ) - Drahtloser Internetzugang f](https://ausschreibungen.usp.gv.at/at.gv.bmdw.eproc-p/public/tender-detail?object=fde58043-87ff-44b0-b6b0-3d089adfba4c-9110011163128_BVergG-VIII-1-Z1_797485) | 2021-07-17 | [Pensionsversicherungsanstalt - Eigene Einrichtungen (RZ) - Drahtloser Internetzugang Patie](https://ausschreibungen.usp.gv.at/at.gv.bmdw.eproc-p/public/tender-detail?object=fde58043-87ff-44b0-b6b0-3d089adfba4c-9110011163128_BVergGKonz-VII-1-Z1_429896) | 533 |
| 2019-10-17 | [Nidarvoll - nye skoler, idrettshall og rehabiliteringssenter - markedsdialog](https://doffin.no/en/Notice/Details/2019-394914) | 2021-03-11 | [Entreprise 92430246/92330551 VA-Bekkeåpning Nidarvoll skole og rehabiliteringssenter](https://doffin.no/en/Notice/Details/2021-332505) | 511 |
| 2025-08-22 | [RFI - Demande d'information pour un portfolio numérique dans l'enseignement secondaire II](https://www.simap.ch/de/project-detail/5f6a053c-7f31-4549-808c-05e2ee581752) | 2026-10-28 | [Appel d'offres public pour une solution de portfolio numérique pour l'enseignement seconda](https://www.simap.ch/de/project-detail/ce1c13d2-0966-4b96-bf24-e69c4495160e) | 432 |
| 2024-02-27 | [Invitasjon til markedsdialog entreprise 2311 Tett bygg - Somatikk i prosjekt Nye Aker](https://doffin.no/en/Notice/Details/2024-102888) | 2025-03-05 | [Prekvalifisering Entreprise 2311 Tett bygg Somatikk - Nye Aker](https://doffin.no/en/Notice/Details/2025-103435) | 372 |
| 2025-03-19 | [TIETOPYYNTÖ: Helsingin kaupungin talousohjauksen tietojärjestelmäratkaisut ja niihin liitt](https://www.hankintailmoitukset.fi/fi/public/procurement/107113/notice/155270/overview) | 2026-02-18 | [Suomi – Tietotekniset palvelut: neuvonta, ohjelmistojen kehittäminen, Internet ja tuki – T](https://ted.europa.eu/en/notice/-/detail/115842-2026) | 335 |
| 2024-03-18 | [Markedsundersøkelse (RFI) for konsulenttjenester innen IT og utvikling](https://doffin.no/en/Notice/Details/2024-104030) | 2025-01-30 | [20250001 Rammeavtale konsulenttjenester IT og utvikling](https://doffin.no/en/Notice/Details/2025-101433) | 318 |
| 2020-11-20 | [MARKTERKUNDUNG MT-mobiles robotisches CT-Gerät](https://ausschreibungen.usp.gv.at/at.gv.bmdw.eproc-p/public/tender-detail?object=fde58043-87ff-44b0-b6b0-3d089adfba4c-FN_240832s_BVergG-VIII-1-Z1_866810) | 2021-09-30 | [MT-mobiles, robotisches CT-Gerät](https://ausschreibungen.usp.gv.at/at.gv.bmdw.eproc-p/public/tender-detail?object=fde58043-87ff-44b0-b6b0-3d089adfba4c-FN_240832s_BVergG-VIII-1-Z2_868666) | 314 |
| 2025-03-25 | [Kutsu markkinavuoropuheluun: Maksukorteilla maksettavat päivittäis- ja kulutustavarat](https://www.hankintailmoitukset.fi/fi/public/procedure/15174/enotice/22314/) | 2026-01-29 | [Suomi – Sekalaiset elintarvikkeet – Maksukorteilla maksettavat päivittäis- ja kulutustavar](https://ted.europa.eu/en/notice/-/detail/65447-2026) | 309 |

### R2 - Contract expiry radar (forward-looking)
- **Rule:** an awarded contract with published end date E must be re-tendered (unless extended) -> expect the call in [E-12 months, E-3 months]. The radar's priority column ranks opportunity for a new supplier (single-bid incumbent, no renewal option left, value > 1M), not the odds that the call comes.
- **Only recurring contracts:** of 3295 award lots with an end date, 2357 run at least 12 months (shorter ones are delivery deadlines of one-off purchases); lots of the same notice with the same end date count once (1045 contracts); windows already closed are dropped.
- **Now:** 720 contracts on the radar (144 windows open now, the rest upcoming), 352 with single-bid incumbents; 176 allow renewal in the award notice, so the buyer may extend them instead.
- **Backtest on TED history:** of 151 random TED contracts that ran 12+ months and ended between Mar 2025 and May 2026, 60% were followed by a call of the same buyer in the same 4-digit CPV class inside the R2 window [E-12m, E-3m] (66% up to the end date). Placebo (same buyers, CPV of another contract): 16% / 17%, so the class link lifts the hit rate 3.7x. Tight match (the new call's own title also shares 2+ words with the old contract, e.g. the same cleaning or laundry service): 13% vs 1% placebo. The lift holds for small and big buyers alike: under 20 calls: 27% vs 7% (n=41); 20-99 calls: 64% vs 12% (n=58); 100+ calls (capped): 81% vs 27% (n=52). Ignoring division-level classes such as 3300 (all medical products) on both sides: 56% vs 14% placebo. Hits include sibling purchases of the same kind (another school, another site), not only the exact same contract; extensions are not visible on TED. **Time placebo (stricter):** for the 44 contracts that ran 2+ years, the same buyer called the same class in the same-length window one year earlier, while the old contract still ran, just as often: 55% in the real window vs 55% a year earlier (16% vs 16% with matching titles; `evidence/r2d_time_placebo.json`). So the radar names buyers likely to buy this class again (60% vs 16% placebo in the backtest); that the contract end sets the timing is not shown. Cases with both URLs: `evidence/r2b_backtest_cases.csv`. **Live check today (2026-11-28):** of the 144 windows open now, 47 (33%) already have a same-class call from the same buyer on TED since the window opened, against 10% placebo (another window's CPV, same buyer notices); without division-level classes such as 3300, 24% vs 7%; 3 with a matching title (e.g. Koleje Małopolskie, level-4 train maintenance, call 2026-11-13). The windows have been open a median of 62 days of about 270, so this share can only grow (`evidence/r2c_live_check_cases.csv`).
- **Which windows get the call:** on TED history, with every window complete, contracts won with a single bid were followed by the call in 50% of 28 (placebo 4%), others in 78% of 59 (placebo 22%): less often, but far above placebo. Live so far: single-bid 23% of 82 (placebo 11%), others 45% of 62 (placebo 10%), but the single-bid windows have been open a median of 59 days against 87, so part of that live gap is time. Contracts that allow renewal: 48% of 25 (placebo 12%) live, others 29% of 119 (placebo 10%). Single-bid is a reason to act early, not a sign the call is near (`evidence/r2b_backtest.json` key by_single_bid, `evidence/r2c_live_check.json` key by_subset; small samples).
- **Supplier play:** contact the buyer before the window opens, offer a market-consultation input; after a single-bid award there is a weak incumbent to unseat, but the call is less certain, so start early and watch for an extension.

### P1 - Procurement plan line -> call (Poland, the tender names its own origin)
- **Rule:** every Polish national contract notice (BZP) says whether it is in the buyer's procurement plan and cites the plan number and line (fields 2.8-2.10). The plan is published in the same official bulletin months earlier, with planned quarter and value per line. A plan line that has no call yet is a dated, public forecast.
- **Measured:** 80% of 4,876 BZP contract notices (one weekday per month, Feb-Nov 2026) cite a plan line. For 150 random cases the line was found in a plan version for 150; the first plan version holding it came a median 49 days before the call; 33% at 90+ days, 61% at 30+ days, 29% under 14 days (line added just before the call). 61% were already in the plan's first version (median 84 days ahead).
- **Read forward (P2, `p2_plan_forward.py`):** 148 random first-version 2026 plans (published 13 Jan - 3 Feb), 368 planned purchases below EU thresholds: 63% already have a BZP call citing that plan line by 27 Nov 2026 (a lower bound: a purchase can also be split, merged or bought without citing the plan), a median 146 days after the plan; of the 54 lines whose planned quarter is over, 74% have their call. 19 lines planned for Q4 2026 have no call yet (PLN 8.4 million): dated predictions anyone can check after the event, listed below.
- **Honest limit:** the plans are public and known to Polish bidders; the value is reading every plan line in time, in one place, and flagging lines with no call yet. Plans are Poland-only here (other countries publish plans in other ways).
- **Source:** BZP keyless API (`evidence/bzp_plans_access.md`). Cases with plan PDF and tender PDF links: `evidence/p1_plan_cases.csv`.

Cases spread over the lead-time range (10th to 90th percentile):

| plan published | plan line (planned quarter, PLN) | tender date | tender | lead days |
|---|---|---|---|---|
| 2026-08-31 | [1.2.16 Doposażenie pracowni szkolnych – dostawa laptopów i licencji na specjalistyczne opr](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000044535/17/P) (quarter not parsed, 479,167 PLN) | 2026-09-01 | [Doposażenie pracowni szkolnych – dostawa laptopów i licencji na specjalistyczne oprogramow](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000417017/01) | 1 |
| 2026-08-21 | [1.1.1 Przebudowa budynku administracyjno-socjalnego na Miejskim Stadionie Lekkoatletycznym](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000040922/02/P) (2026-Q3, 470,000 PLN) | 2026-09-01 | [Przebudowa budynku administracyjno-socjalnego na Miejskim Stadionie Lekkoatletycznym w Czę](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000415681/01) | 11 |
| 2026-03-06 | [1.2.5 Dostawy mięsa, podrobów, wędlin i konserw](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000142641/01/P) (quarter not parsed, 434,000 PLN) | 2026-04-07 | [Dostawy mięsa, podrobów i wędlin](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000186854/01) | 32 |
| 2026-05-19 | [1.3.49 „Przeprowadzenie kontroli obiektu budowlanego (tzw. rocznego) zgodnie z wymogami pr](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000053435/04/P) (2026-Q2, 38,312 PLN) | 2026-07-07 | [Przeprowadzenie kontroli obiektu budowlanego (tzw. rocznego) zgodnie z wymogami przepisów ](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000327952/01) | 49 |
| 2026-05-25 | [1.1.22 Zakup i montaż klimatyzacji w świetlicach wiejskich w miejscowościach: Pokrytki, Cz](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000042942/04/P) (2026-Q3, 121,951 PLN) | 2026-08-04 | [Zakup i montaż klimatyzacji w świetlicach wiejskich w miejscowościach: Pokrytki, Czarnocin](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000377590/01) | 71 |
| 2026-01-15 | [1.3.12 Opracowanie dokumentacji projektowej pn. "Rozbudowa skrzyżowania DW nr 212 z DW nr ](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000038122/01/P) (quarter not parsed, 200,000 PLN) | 2026-06-02 | [Opracowanie dokumentacji projektowej wraz z pełnieniem nadzoru autorskiego dla zadania pn.](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000272909/01) | 138 |
| 2026-02-25 | [1.3.1 Usługa sprzątania i utrzymania czystości pomieszczeń, ciągów komunikacyjnych oraz te](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000127924/01/P) (2026-Q3, 549,453 PLN) | 2026-10-06 | [USŁUGA SPRZĄTANIA I UTRZYMANIA CZYSTOŚCI POMIESZCZEŃ, CIĄGÓW KOMUNIKACYJNYCH ORAZ TERENÓW ](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetNoticePdf?noticeNumber=2026/BZP%2000474092/01) | 223 |

Open predictions: Q4 2026 plan lines with no call yet on 27 Nov 2026 (top 10 by value of 19; `evidence/p2_open_plan_lines.csv`):

| plan published | buyer | planned purchase | PLN |
|---|---|---|---|
| 2026-01-13 | OŚRODEK POMOCY SPOŁECZNEJ W SOKÓŁCE | [Zamówienie publiczne na świadczenia specjalistycznych usług opiekuńczych dla osób z zaburz](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000026047/01/P) | 2,272,720 |
| 2026-01-20 | Samorządowe Centrum Usług Wspólnych Gminy Łącko | [Zakup i dostawa artykułów żywnościowych dla Samorządowego Centrum Usług Wspólnych Gminy Łą](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000050875/01/P) | 900,000 |
| 2026-01-27 | Teatr Żydowski im. Estery Rachel i Idy Kamińskich - Centrum Kultury Jidysz | [Usługi ochrony stałej oraz kwalifikowanej.](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000070591/01/P) | 530,000 |
| 2026-01-27 | Ośrodek Pomocy Społecznej w Pszczynie | [Zapewnienia schronienia dla osób bezdomnych z terenu gminy Pszczyna w 2027 roku](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000069587/01/P) | 506,148 |
| 2026-01-20 | Środowiskowy Ośrodek Pomocy Społecznej w Brwinowie | [Świadczenie usług schronienia dla osób bezdomnych dla osób z gminy Brwinów z usługami opie](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000049629/01/P) | 459,900 |
| 2026-02-03 | PUBLICZNA SZKOŁA PODSTAWOWA NR 5 IM. STEFANA ŻEROMSKIEGO W OSTROWCU ŚWIĘTOKRZYSKIM | [Usługa cateringowa dla uczniów Publicznej Szkoły Podstawowej nr 5 im. Stefana Żeromskiego ](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000093077/01/P) | 410,000 |
| 2026-01-27 | TEATR ATENEUM im. STEFANA JARACZA | [Ochrona fizyczna Teatru](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000070780/01/P) | 400,000 |
| 2026-01-20 | Samorządowe Centrum Usług Wspólnych Gminy Łącko | [Dostawa oleju opałowego do Hali Widowiskowo-Sportowej i placówek oświatowych Gminy Łącko](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000050875/01/P) | 400,000 |
| 2026-01-13 | Miejski Urząd Pracy w Płocku | [Świadczenie usług pocztowych](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000026074/01/P) | 300,000 |
| 2026-01-13 | DOM POMOCY SPOŁECZNEJ W SREBRNEJ GÓRZE | [Dostawa oleju opałowego lekkiego](https://ezamowienia.gov.pl/mo-board/api/v1/Board/GetTenderPlanFile?bzpNoticeNumber=2026/BZP%2000028028/01/P) | 287,805 |

### P3 - Cited registry IDs (the P1 rule in Italy, Czechia and Romania)
- **Rule:** a tender prints the ID of the public record it comes from, and that record is public first. Poland: the plan line (P1). Italy: the CUP project code, given to every public investment when it is decided and published on OpenCUP with its registration date, and the CUI line of the buyer's purchase programme. Czechia: the EU project number, which holds the year of the funding call. Romania: the SMIS code of an EU-funded project.
- **Measured:** 30% of the 234 Italian tenders with documents cite a CUP (94 of 636 Italian tenders counting notice text). For 90 of them OpenCUP gives the registration date of the oldest cited CUP: a median 514 days before the tender, 79% at 90+ days, 59% at 365+ days (496 days if a tender citing several CUPs is dated by its newest; 561 with one value per buyer, 74 buyers). 12% cite a CUI programme line (year in the code only); in Romania 16% of tenders with documents cite a SMIS project (no date in the code; not looked up). In Czechia 24% of tenders with documents cite an EU project number from a funding call at least 2 years before the tender (the year is in the number; year-granular).
- **Read forward (P4):** from OpenCUP's PNRR project list published 19 Feb 2024 (data of 9 Feb), 14,055 projects registered Nov 2023 - Jan 2024 need a purchase (works, goods, services); 39% got an ANAC contract code (CIG) citing them between 1 Mar 2024 and 28 Feb 2025, a median 250 days after registration. Sanity check (not a test, grants need no contract): 0% of the 52,054 grant projects of the same months. Procedure: 94% of the first contracts were direct awards (affidamento diretto); only 0.9% of the projects got an open or competitive call, 14% of the 88 projects of EUR 5M+, and 1.4% of the 71 works projects of EUR 1M+, the slice where a competitive call was most expected. Of all 9,682 contracts that followed, 96% were direct awards (median EUR 12,640); by value 70%, or 50% without the single largest contract (EUR 398M, top 20 in `evidence/p4_top20_contracts.csv`). For most of these projects the CUP is the only public moment before the money is spent: the supplier has to be known to the buyer by then. Limit: tenders before Mar 2024 carry no date in our files, so this is 'a tender in the next 12 months', not 'first tender ever'. Source: `evidence/p4_cup_forward.json`, `evidence/p4_cup_cases.csv`.
- **Honest limit:** a CUP is a project, not a tender: one project can need several tenders, and some CUPs are held by the funder (a ministry or region), not the buyer. The date is OpenCUP's registration date; the page may go public later. No LLM, regex only.
- **Source:** `evidence/p3_cited_cases.csv` (tender URL and OpenCUP page per row), `evidence/p3_cited_ids.json`. Tender links are the dataset's source URLs; some Italian portals take a notice down after its deadline (one row below returned 404 on 28 Nov 2026), so the OpenCUP page is the stable link.

| CUP registered | project (OpenCUP) | tender date | tender | lead days |
|---|---|---|---|---|
| 2026-09-10 | [SVILUPPO DI UNA PIATTAFORMA INTELLIGENTE PER LA RICERCA DI AGEVOLAZIONI E INCENT](https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/D56G26000250005) | 2026-09-15 | [Affidamento diretto del servizio di progettazione, sviluppo, messa in esercizio ](https://place-vda.aflink.it/portalegare/index.php/bandi?getdettaglio=yes&bando=1293147&tipobando=Bando&tipoDoc=BANDO_GARA_PORTALE&xslt=XSLT_BANDO_GARA_PORTALE&scadenzaBando=2026-09-18T18%3A00%3A00) | 5 |
| 2026-02-13 | [FORNITURA ARREDI SCOLASTICI ASILO NIDO E SCUOLA MATERNA.](https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/F74D26000210007) | 2026-07-22 | [Italia – Arredo scolastico – PROCEDURA APERTA PER LA FORNITURA DI ARREDI DIDATTI](https://ted.europa.eu/en/notice/-/detail/507925-2026) | 159 |
| 2025-06-06 | [I.I.S. L. PALMA ITI ITG GREEN FALCONE BORSELLINO](https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/I54D25004200007) | 2026-10-29 | [Smart Labs - Costruire Competenze, Abilitare Futuri - RSO4.2.A3.B-FESRPN-CL-2025](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=40ed94b360f4b027) | 510 |
| 2023-12-20 | [FONDAZIONE BRUNO KESSLER](https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/C63C23001090006) | 2026-09-08 | [Italia – Apparecchiature per incisioni a secco – PROCEDURA NEGOZIATA SENZA PREVI](https://ted.europa.eu/en/notice/-/detail/618187-2026) | 993 |
| 2022-05-13 | [SCUOLA PRIMARIA](https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/D38H22000920006) | 2026-07-01 | [FORNITURA DI ARREDI IN SERIE DA APPOGGIO PER LA NUOVA SCUOLA PRIMARIA DI VIA OLI](https://pubblicitalegale.anticorruzione.it/avvisi/9313ad0a-8ea1-4d33-8786-fada0af2f88a) | 1510 |

### P5 - ID-shape miner: which parent records do tenders cite? (found by the documents)
- **Method:** every ID-like token in the first 60,000 characters of the 5,877 tenders' documents is reduced to its shape (letter -> A, digit -> 9), and shapes are ranked per country by how many different buyers print them. A hand-written stop-list drops law and Official Journal citations, tax ids, dates and template text. No LLM; the ranking knows no country, but the stop-list and the labels are written by us (it names some national tax-id formats so personal ids are never kept).
- **Result:** 71 shapes printed by 8+ buyers in 20 countries. All 4 registries we had found by reading come back on their own, near the top of their country: CZ EU project number (CZ operational programmes) rank 1; IT CUP project code (OpenCUP) rank 1; IT CUI programme code (MIT three-year plan) rank 3; PL BZP procurement plan line rank 1. The rest are leads for the next country, labelled with our reading of the examples only, not checked against the registry.
Where the ID holds a year, the last column gives the share of citing tenders whose ID year is before the tender's own year (median gap in years): a year-level lead only, the exact registration date is not looked up.

| country | shape | tenders | buyers | example | what it is | ID year before tender year |
|---|---|---|---|---|---|---|
| EL | `99AAAA999999999` | 185 | 148 | `26PROC018312242` | unchecked: KIMDIS procurement record (PROC), year in prefix | 0% (median 0 y) |
| HU | `AAA999999999999` | 193 | 114 | `EKR002053842023` | unchecked: EKR procedure id (the procedure itself, not a parent) |  |
| NL | `AA-999999` | 154 | 110 | `TN-597741` | unchecked: TenderNed id (the procedure itself, not a parent) |  |
| EL | `99AAA999999999` | 80 | 70 | `25REQ018173268` | unchecked: KIMDIS primary request (REQ), checked in KIMDIS open data by P6 (p6_kimdis_req.py); in 78 of 80 tenders citing both, its running number is lower than the PROC record's (order, not a date) | 6% (median 0 y) |
| IT | `A99A99999999999` | 67 | 55 | `E57F22000070003` | CUP project code (OpenCUP) (dated both ends (P3, P4)) |  |
| PL | `99999999/99/A` | 56 | 54 | `00137646/07/P` | BZP procurement plan line (dated both ends (P1, P2)) |  |
| RO | `9999999_9999_AAAAA9999999` | 37 | 34 | `4541165_2026_PAAPD1627792` | unchecked: SEAP annual procurement plan line (PAAP), buyer tax id + plan year | 8% (median 0 y) |
| CZ | `AA.99.99.99/99/99_999/9999999` | 47 | 29 | `CZ.06.01.01/00/23_079/0006590` | EU project number (CZ operational programmes) (dated both ends for a sample (P3)) |  |
| CZ | `A9999-999999` | 30 | 26 | `Z2026-046454` | unchecked: NEN procedure id (the procedure itself, not a parent) |  |
| PL | `AAAA.99.99-AA.99-9999/99` | 27 | 26 | `FELD.08.07-IZ.00-0052/25` | unchecked: EU regional programme project number (FE...), call year at the end | 100% (median 2 y) |
| LV | `9.9.9.9/9/99/A/999` | 36 | 22 | `4.2.1.8/2/25/I/004` | unchecked: EU funds project number, year inside | 100% (median 1 y) |
| IT | `A99999999999999999999` | 29 | 20 | `S00586190217202300045` | CUI programme code (MIT three-year plan) (year only (P3)) |  |
| FI | `AA/9999/9999` | 27 | 19 | `VN/3556/2020` | unchecked: government case number with year (VN = Valtioneuvosto); 2 of 2 examples not found on the public project register (valtioneuvosto.fi/hanke, checked 28 Nov 2026), so likely an internal case file, not a public early signal | 85% (median 2 y) |
| RO | `99999999_9999_AAAAA9999999` | 16 | 14 | `23706189_2026_PAAPD1625734` | unchecked: SEAP annual procurement plan line (PAAP), buyer tax id + plan year | 12% (median 0 y) |
| SK | `AAA-AAAAA-999-9999-AA-AAAA` | 8 | 8 | `PSK-MIRRI-622-2024-DV-EFRR` | unchecked: EU-funded project code (EFRR = ERDF), year inside | 100% (median 2 y) |

Full list with 3 examples per shape: `evidence/p5_id_shapes.csv`.

## Rule cards found automatically by the angle miner

Each card is a trigger type that tender documents themselves cite as the reason for the purchase, with the measured lead time from the trigger's own date to the tender.

### M1 - Funding award or approval
- **Family:** funding. **Cases:** 30 tenders. **Median lead:** 1152 days (p25 674, p75 1434).
- **Where it is public before the tender:** Award lists, approved project registers, and board or agency decisions granting subsidies or grants, often in minutes or official gazettes
- **Example:** 2026-05-04: "decreto di concessione del finanziamento n. 101582 del 4/05/2026 con il quale è stato assegnato all'Istituto un contributo di € 200.500,00 (IVA inclusa) a valere sui fondi FESR" -> tender 2026-10-26 [REALIZZAZIONE LABORATORI SPORTIVI](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=9e864c5775c8ea26) (175 days)

### M2 - EU grant agreement signed
- **Family:** funding. **Cases:** 17 tenders. **Median lead:** 272 days (p25 168, p75 569).
- **Where it is public before the tender:** Signed grant or co-financing agreements on EU fund portals (ERDF, CEF, INTERREG, RRF/PNRR, EAFRD) and the beneficiary's website or press release
- **Example:** 2025-09-01: "Umowa nr UDA-FEPD.08.02.-IZ.00-0004/24-00 zawarta w Białymstoku w dniu 01.09.2025 r. o dofinansowanie projektu „Zostanę Fachowcem”" -> tender 2026-06-22 [Doposażenie międzyszkolnych pracowni w narzędzia do realizacji kształc](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08ded076-a8c5-9aea-5fad-9500015f9273) (294 days)

### M3 - Strategy or planning document adopted
- **Family:** law_strategy. **Cases:** 16 tenders. **Median lead:** 1246 days (p25 565, p75 1522).
- **Where it is public before the tender:** Adopted institutional, digital, or strategic plans and directives published on the organisation's website or in board or council minutes
- **Example:** 2025-09-29: "la deliberazione del Consiglio Comunale n. 164 del 29/09/2025 con la quale è approvato il Documento Unico di Programmazione (DUP) 2026/2028" -> tender 2026-10-06 [Italia – Parchimetri – Fornitura di 80 parcometri](https://ted.europa.eu/en/notice/-/detail/688362-2026) (372 days)

### M4 - Annual or multi-year budget approval
- **Family:** plan_budget. **Cases:** 14 tenders. **Median lead:** 240 days (p25 204, p75 296).
- **Where it is public before the tender:** Council, board, or agency budget documents, budget forecasts, and investment plans published with meeting agendas and minutes
- **Example:** 2025-12-19: "la deliberazione del Consiglio Comunale n. 248 del 19/12/2025 con la quale è stato approvato il bilancio di previsione finanziario 2026/2028" -> tender 2026-10-06 [Italia – Parchimetri – Fornitura di 80 parcometri](https://ted.europa.eu/en/notice/-/detail/688362-2026) (291 days)

### M5 - Needs or feasibility study completed
- **Family:** other. **Cases:** 11 tenders. **Median lead:** 565 days (p25 184, p75 1133).
- **Where it is public before the tender:** Needs assessments, feasibility or market studies, and room programmes referenced in council papers, tender-preparation reports, or public project files
- **Example:** 2025-11-21: "LIITE 05b Ilolan koulun tarveselvitys 21.11.2025" -> tender 2026-08-04 [Ilolan koulun peruskorjauksen ja korvaavan uudisrakennushankkeen sähkö](https://www.hankintailmoitukset.fi/fi/public/procedure/35625/enotice/54150/) (256 days)

### M6 - Building permit or zoning decision
- **Family:** building. **Cases:** 11 tenders. **Median lead:** 254 days (p25 104, p75 1003).
- **Where it is public before the tender:** Building permits, zoning or structure plan adoption, and permit registers published by municipal or voivodeship authorities
- **Example:** 2021-09-08: "Dato: 08.09.2021 Eiendom: 178/1/0/0 Tiltakshaver: KULTUR- OG IDRETTSBYGG OSLO Tiltaksart: Oppføring" -> tender 2023-01-19 [Totalentreprise Mortensrud Idrettspark; Midlertidigheter, landhockey o](https://doffin.no/en/Notice/Details/2023-675973) (498 days)

### M7 - Spending authorisation resolution
- **Family:** council. **Cases:** 10 tenders. **Median lead:** 394 days (p25 96, p75 973).
- **Where it is public before the tender:** Council, board, or director-general deliberations authorising expenditure, spending ceilings, or multi-year commitments in published resolutions
- **Example:** 2026-05-14: "Por Resolução de Conselho de Ministros n.º 96/2026, assinada em 14/05/2026, publicada no Diário da República n.º 99, 1.ª série, de 22 de maio de 2026, fica autorizado o Conselho Di" -> tender 2026-06-24 [2325000320 - Renovação tecnológica e reforço de licenciamento da infra](https://files.diariodarepublica.pt/cp_hora/2026/06/120/419964888.pdf) (41 days)

### M8 - Merger, reorganisation or central purchasing body
- **Family:** other. **Cases:** 9 tenders. **Median lead:** 452 days (p25 247, p75 675).
- **Where it is public before the tender:** Ministerial or regional decisions on mergers, reorganisations, or establishing central purchasing units, published in official gazettes and council minutes
- **Example:** 2025-01-28: "Regionfullmäktige beslutade den 28 januari 2025 (RS 2023-0758) att inrätta en inköpscentral vid Fastighets- och servicenämnden med start den 1 februari 2025" -> tender 2026-10-08 [Upphandling av diagnostiska bildskärmar SLL832](https://www.e-avrop.com/medicarrier/e-Upphandling/Announcement.aspx?id=74424) (618 days)

### M9 - Technical project or pre-project approved
- **Family:** council. **Cases:** 8 tenders. **Median lead:** 420 days (p25 321, p75 1355).
- **Where it is public before the tender:** Approved pre-projects, technical reports, project memoranda, and project applications recorded in health board, school, or council minutes
- **Example:** 2025-10-09: "VISTA la delibera del Consiglio di Istituto n. 52 del 9/10/2025 con la quale è stato approvato il progetto per la realizzazione di laboratori didattici tecnologici professionalizza" -> tender 2026-10-26 [REALIZZAZIONE LABORATORI SPORTIVI](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=9e864c5775c8ea26) (382 days)

### M10 - Regulatory designation or legal mandate
- **Family:** decision. **Cases:** 8 tenders. **Median lead:** 393 days (p25 241, p75 961).
- **Where it is public before the tender:** Designations by regulators or cybersecurity authorities, new laws, and EU implementing regulations published in official journals or regulator registers
- **Example:** 2026-02-05: "byla rozhodnutím Národního úřadu pro kybernetickou a informační bezpečnost dne 05.02.2026 určena povinnou osobou" -> tender 2026-10-14 [Navigační systém pro ORL vč. spotřebního materiálu](https://tenderarena.cz/profil/FakultninemocniceOstrava) (251 days)

### M11 - Procurement programme approved
- **Family:** plan_budget. **Cases:** 6 tenders. **Median lead:** 352 days (p25 149, p75 621).
- **Where it is public before the tender:** Triennial, biennial, or annual procurement or purchasing plans published by the organisation or in its council and board minutes
- **Example:** 2023-12-22: "la programmazione biennale degli acquisti di beni e servizi della ASL Roma 6 ... per il biennio 2024/2025 ed approvata con giusta Deliberazione958 del 22/12/2023" -> tender 2025-10-30 [GARA A PROCEDURA APERTA PER LA DEFINIZIONE DI UN ACCORDO QUADRO AI SEN](https://pubblicitalegale.anticorruzione.it/avvisi/f44cacf9-a724-40f0-9a22-036eb7593ce5) (678 days)

### M12 - Current contract expiry or extension
- **Family:** prior_contract. **Cases:** 5 tenders. **Median lead:** 1058 days (p25 313, p75 1612).
- **Where it is public before the tender:** Contract registers and transparency portals showing expiry dates, repeated extensions, or running framework contracts
- **Example:** 2026: "De huidige overeenkomst voor levering en onderhoud van woningaanpassingen, deurautomaten en plafondliften in het kader van de Wmo, eindigt in 2026." -> tender 2026-06-06 [Woningaanpassingen, deurautomaten en plafondliften](https://www.tenderned.nl/aankondigingen/overzicht/427930) (156 days)

### M13 - Funding call published
- **Family:** funding. **Cases:** 4 tenders. **Median lead:** 835 days (p25 519, p75 1249).
- **Where it is public before the tender:** Calls for proposals and funding notices (aviso/aviso-convite, subsidy calls, programme calls) on managing authority, agency, or ministry websites
- **Example:** 2022-03-08: "previsto no Aviso Convite n.º 03/C01-i01/2022, de 8 de março de 2022 (doravante Aviso Convite)" -> tender 2026-06-01 [Portugal – Instrumentos e dispositivos dentários e de subespecialidade](https://ted.europa.eu/en/notice/-/detail/372249-2026) (1546 days)

### M14 - Earlier tender failed or cancelled
- **Family:** prior_contract. **Cases:** 4 tenders. **Median lead:** 89 days (p25 73, p75 131).
- **Where it is public before the tender:** Earlier tender notices and cancellation or non-award notices on national or EU procurement portals (TED, national e-procurement platforms)
- **Example:** 2025-10-13: "Europese aanbestedingsprocedure (TenderNed nr. 549122, gepubliceerd 13 oktober 2025, inschrijfdeadline 5 december 2025)" -> tender 2026-01-15 [Motivering onderhandse procedure - EFC](https://www.tenderned.nl/aankondigingen/overzicht/408220) (94 days)
- **Tested on TED (the miner found this card; TED checks it):** of 259 TED procedures in 2025 that ended with no winner, 36% were followed within 180 days by the same buyer's call for the same object (same 4-digit CPV class and 2+ title words), vs 17% after 259 procedures that did award a winner, and 2% placebo (another procedure's object checked on the same buyer's calls); median 29 days; counting only calls 14+ days later (no quick relaunches): 26% vs 12%. Both groups' buyers publish the same number of calls (median per 180 days), so this is not a big-buyer effect. Example: [Lettország – Üzleti szolgáltatások: jog, marketing, tanácsadás, munkaerő-felvétel, nyomtat](https://ted.europa.eu/en/notice/-/detail/186803-2025) ended with no winner on 2025-03-24 -> [Lettország – Üzleti szolgáltatások: jog, marketing, tanácsadás, munkaerő-felvétel, nyomtat](https://ted.europa.eu/en/notice/-/detail/293922-2025) on 2025-05-07 (44 days). Cases: `evidence/m14_failed_backtest_cases.csv`.

### M15 - Ministerial or government funding decree
- **Family:** funding. **Cases:** 4 tenders. **Median lead:** 801 days (p25 723, p75 1273).
- **Where it is public before the tender:** Published ministerial decrees, government resolutions, CIPESS or national budget law allocations in official gazettes and government sites
- **Example:** 2022-11-29: "decreti ministeriali di finanziamento 29 novembre 2022, n. 310" -> tender 2026-11-03 [fornitura Piattaforma Software Didattica, la Consulenza Progettuale e ](https://sardegnacat.regione.sardegna.it/Application/CustomDoc/DettaglioProcedura.asp?ID=1023406) (1435 days)

### M16 - Strategic designation or site decision
- **Family:** council. **Cases:** 3 tenders. **Median lead:** 2822 days (p25 2648, p75 2829).
- **Where it is public before the tender:** Government strategic-investment designations, municipal or university land acquisitions, citizen budget selections, and private proposals recorded in council or government minutes
- **Example:** 2013-05: "I mai 2013 ble det etter lang tids debatt besluttet at et nytt Munch museum skal bygges i Bjørvika, ved byens havneområde." -> tender 2019-02-27 [Nytt Munchmuseum - anskaffelse - M038 - AV-utstyr](https://doffin.no/en/Notice/Details/2019-338405) (2128 days)

## Dated proof cases from tender documents (quote -> tender)

| trigger date | trigger (quoted from the tender's own documents) | tender date | tender | lead days |
|---|---|---|---|---|
| 2024-11-08 | PNRR grant financing contract signed: "conform contractului de finantare 1911/122/133/08.11.2024" | 2026-02-10 | [România – Echipament şi accesorii pentru computer – Furnizare echipamente medicale digital](https://ted.europa.eu/en/notice/-/detail/95110-2026) | 459 |
| 2026-05-04 | EU structural fund grant awarded to institute: "decreto di concessione del finanziamento n. 101582 del 4/05/2026 con il quale è stato assegnato all'Istituto un contributo di € 200.500,00 (IVA inclusa) a valer" | 2026-10-26 | [REALIZZAZIONE LABORATORI SPORTIVI](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=9e864c5775c8ea26) | 175 |
| 2024-11-13 | EU-funded project financing contract signed: "Contractul de finanțare G 2024-81692/13.11.2024 - „Hub-ul Român de Hidrogen și Noi Tehnologii Energetice – Ro-HydroHub”" | 2026-08-18 | [România – Maşini de laminare – Achiziție Echipamente de laborator destinate activităților ](https://ted.europa.eu/en/notice/-/detail/571119-2026) | 643 |
| 2024-08-07 | council president decree approved innovation project and budget: "Mitjançant Decret de Presidència núm. 2024-0000985, de 7 d'agost de 2024, es va aprovar el projecte ALT CAMP Ecosistema Rural Innovador, amb un pressupost d'exe" | 2026-07-31 | [Contractació del servei de videoassistència per a persones grans, en el marc del projecte ](https://contractaciopublica.cat/ca/detall-publicacio/c663a31b-bce0-4d22-8967-5a74937c1dbe/300851328) | 723 |
| 2026-06-19 | EU ERDF non-repayable grant agreement signed for the project: "on the basis of the concluded NON-REPAYABLE FINANCIAL CONTRIBUTION AGREEMENT No. MZP-PSK-401202F989 dated June 19, 2026" | 2026-10-02 | [Návrh opatrení pre zavedenie inteligentného zberu ZKO v Meste Trebišov](https://www.uvo.gov.sk/vestnik-a-registre/vestnik/oznamenie/detail/1419739) | 105 |
| 2025-09-01 | EU co-funding grant agreement signed for the project: "Umowa nr UDA-FEPD.08.02.-IZ.00-0004/24-00 zawarta w Białymstoku w dniu 01.09.2025 r. o dofinansowanie projektu „Zostanę Fachowcem”" | 2026-06-22 | [Doposażenie międzyszkolnych pracowni w narzędzia do realizacji kształcenia
zawodowego z po](https://ezamowienia.gov.pl/mo-client-board/bzp/notice-details/08ded076-a8c5-9aea-5fad-9500015f9273) | 294 |
| 2024-12-17 | EU-funded research project financing contract signed: "fonduri europene alocate proiectului ”Dezvoltarea cercetării genomice în România (ROGEN)”, Contract de finanţare nr. nr. 96006 / 17.12.2024, cod SMIS-324809" | 2026-06-09 | [România – Reactivi de laborator – Reactivi si consumabile medicale ROGEN](https://ted.europa.eu/en/notice/-/detail/392212-2026) | 539 |
| 2025 | national PNRR school call (Scuola 4.0) funding award: "Investimento 3.2 "Scuola 4.0" – Avviso MIM prot. n. 89057/2025 – Codice progetto M4C1I3.2-2025-1523-P-56500" | 2026-06-26 | [Italia – Attrezzature elettriche – I.I.S.S. Vespucci di Gallipoli - Affidamento fornitura ](https://ted.europa.eu/en/notice/-/detail/439478-2026) | 541 |
| 2025-10-02 | ministry authorised funding for the project: "nota di autorizzazione AOOGABMI 0168443 del 02/10/2025, che assegna euro 201.000,00 al progetto RSO4.2.A3.B-FESRPN-CL-2025-41" | 2026-10-29 | [Smart Labs - Costruire Competenze, Abilitare Futuri - RSO4.2.A3.B-FESRPN-CL-2025-41](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=40ed94b360f4b027) | 392 |
| 2025-10-09 | school council approved laboratory project: "VISTA la delibera del Consiglio di Istituto n. 52 del 9/10/2025 con la quale è stato approvato il progetto per la realizzazione di laboratori didattici tecnolog" | 2026-10-26 | [REALIZZAZIONE LABORATORI SPORTIVI](https://www.acquistinretepa.it/opencms/opencms/scheda_altri_bandi.html?idBando=9e864c5775c8ea26) | 382 |
| 2026-03-17 | municipal board approved inclusion of investments in state local cooperation fund: "Consta certificado de acuerdo de JGL, de fecha 17 de marzo de 2026, de aprobación para la inclusión de las siguientes inversiones en el Fondo de cooperación eco" | 2026-09-23 | [Suministro e instalación de sistema de aerotermia y calderas para la Casa Consistorial,](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=L%2BuWxvoxTqP5Rey58Yagpg%3D%3D) | 190 |
| 2023-12-29 | municipal plenary approved municipalization of day-centre activity: "Por acuerdo de Pleno del fecha 29-12-2023 se aprobó con carácter definitivo el expediente de municipalización para el ejercicio de la actividad económica de Cen" | 2026-10-26 | [Suministro de mobiliario , equipamiento técnico e instalación informática](https://contrataciondelestado.es/wps/poc?uri=deeplink:detalle_licitacion&idEvl=%2BuoiRbcbyWusNfRW6APEDw%3D%3D) | 1032 |
| 2025-12-24 | recovery fund (PNRR) grant contract signed: "Cod proiect: RUE 4, Nr/data contract finanţare: 4.PI/I4/C9/24.12.2025 Tip de finantare : Program/Proiect: Planul National de Redresare si Rezilienta – PNRR II.2" | 2026-09-07 | [România – Instrumente de verificare a proprietăţilor fizice – Achiziție Echipamente de lab](https://ted.europa.eu/en/notice/-/detail/613088-2026) | 257 |
| 2022 | fire destroyed sports hall (incident): "Ersatzneubau für die im Jahre 2022 durch einen Brand zerstörte Zweifeldsporthalle" | 2026-10-27 | [Ersatzneubau Sporthalle Schleptrup, Lieferung und Montage Sportgeräte](https://oeffentlichevergabe.de/ui/en/search/details?noticeId=25975046) | 1760 |
| 2021-11-26 | NFOŚiGW supervisory board approved grant for building thermal retrofit: "uchwały Rady Nadzorczej NFOŚiGW z dnia 26.11.2021 r., nr 315/21, w wyniku pozytywnego rozpatrzenia przez NFOŚiGW wniosku Beneficjenta" | 2026-06-05 | [Polska – Roboty budowlane – Wykonanie robót budowlanych w formule zaprojektuj i wybuduj dl](https://ted.europa.eu/en/notice/-/detail/386441-2026) | 1652 |
| 2024-10-11 | board deemed private proposal in public interest: "In data 11/10/2024 il Consiglio di amministrazione del CDN ha deliberato il pubblico interesse della proposta ricevuta, approvando tra l'altro la relazione (Pub" | 2025-02-05 | [PROGETTO DI REALIZZAZIONE DEL SISTEMA INTEGRATO DI GESTIONE DEI RIFIUTI DEL CONSORZIO DEI ](https://pubblicitalegale.anticorruzione.it/avvisi/491854b2-3604-4508-8d8b-0167837c745f) | 117 |
| 2023-07-04 | regional water agency subsidy call resolved for pipe renewal and metering digitalisation: "AGÈNCIA CATALANA DE L'AIGUA. SUBVENCIONS PER A LA REALITZACIÓ D'ACTUACIONS PER A LA MILLORA I RENOVACIÓ DE LES XARXES DE SUBMINISTRAMENT D'AIGUA EN BAIXA ... FE" | 2026-06-17 | [SUBSTITUCIÓ DE TRAMS DE CANONADES D’AIGUA EN BAIXA I DIGITALITZACIÓ DELS COMPTADORS](https://contractaciopublica.cat/ca/detall-publicacio/c5e2873e-f6b8-41ba-90ab-202886ae3577/300803499) | 1079 |
| 2026-08-05 | EU rural development grant contract signed: "proiect finantat din Fondul European Agricol pentru Dezvoltare Rurală prin PLANUL STRATEGIC 2023 – 2027, cotractul de finantare C36020808213952203615 /05.08.202" | 2026-09-18 | Achiziție tractor cu accesorii în cadrul proiectului  ACHIZIȚIE UTILAJE PENTRU ÎNTREȚINERE | 44 |
| 2026-03-02 | research centre project funding contract signed: "Contract finantare nr. 10CoEx / 02.03.2026 Competiţia PN-IV-PRO-CoEx-2024-1" | 2026-09-03 | [România – Computer de birou – Echipamente IT și licențe software pentru activități de cerc](https://ted.europa.eu/en/notice/-/detail/608228-2026) | 185 |
| 2026-03-02 | research centre excellence grant contract signed: "Proiectului SEARCH-VASC finanțat prin Programul 5.6 - Parteneriat pentru Inovare... Contract finantare nr. 10CoEx / 02.03.2026" | 2026-08-17 | [România – Reactivi de laborator – Materiale, reactivi, consumabile și alte produse similar](https://ted.europa.eu/en/notice/-/detail/568246-2026) | 168 |
| 2026-05-26 | EU-co-financed funding contract signed for the project: "Contract de finantare C36020808220931602173/26.05.2026 Tip de finantare : Program / Proiect Program/Proiect: Planul Strategic (PS) 2023-2027" | 2026-09-29 | Furnizare bunuri pentru obiectivul de investiții „ Achizitie autogreder pentru comuna Slob | 126 |
| 2024-12-30 | national budget law allocated funds for public building energy efficiency: "L’art. 1, commi 513 e 519, della Legge 30/12/2024 n. 207 ... ha previsto lo stanziamento di 1.381 milioni di euro per l’anno 2025" | 2026-03-16 | [Proposta di Partenariato Pubblico Privato per l’efficientamento energetico del patrimonio ](https://pubblicitalegale.anticorruzione.it/avvisi/f123c247-36ee-4e6f-ba4e-1fd5820965e8) | 441 |
| 2024-12-11 | PNRR project funding contract signed for hospital IT modernisation: "stabilit prin contractul de finanțare nr. 2052/50/I.3.3./11.12.2024 finanțat prin PNRR" | 2026-02-03 | [România – Sisteme de control al accesului – Furnizare SISTEM CONTROL ACCES în cadrul proie](https://ted.europa.eu/en/notice/-/detail/76368-2026) | 419 |
| 2025 | PRR funding call (Aviso Convite) for hospital equipment acquisition: "Candidatura PRR – Aviso Convite 06/C01-i04/2025 ... Investimento RE-C01-i04 Modernização e renovação de áreas hospitalares e equipamentos para hospitais" | 2026-05-06 | [Portugal – Equipamento médico – AQ Eletrobisturis, Mesa Jackson, Gamma PRO STD + Tablet e ](https://ted.europa.eu/en/notice/-/detail/311455-2026) | 490 |
| 2021 | council launched play strategy: "the Council launched an ambitious Play Strategy in 2021, designed to guide the planning, sustainable management, and development" | 2026-10-20 | [TENDER FOR THE CONSTRUCTION OF NEW PLAYPARK AT RIVERSIDE WALK, DROMORE](https://etendersni.gov.uk/epps/notices/viewPublishedContractNotice.do?resourceId=6781520&documentId=6796790&noticeType=4&extId=0bb26a0f-4af0-4c05-bfb7-6f7e1e9b98f9&lang=en&noticeId=6786719&isNational=false) | 2118 |

### Independent check: could an outsider see the trigger before the tender?

A web search (outside the tender documents) for the top 12 cases above found an independent public page for 5: 1 showing the exact trigger, 4 showing the project or decision but not the exact quoted act. The rest were not found in 1-3 searches (council registers and funder lists are often not indexed). So the quoted date is reliable, but outside visibility varies by source: watch the funder lists and council registers the cards name. Details: `evidence/verification_round2.md`, `evidence/verification.md`.

| buyer | trigger | trigger date | tender date | independent page (date) | status |
|---|---|---|---|---|---|
| ORASUL MIZIL (RO) | PNRR grant financing contract signed (contract 1911/122/I3.3/08.11.202 | 2024-11-08 | 2026-02-10 | [2025-12-18 (communique date from URL)](https://primaria-mizil.ro/pdf/18.12.2025/Comunicat%20inceput%20DIGITALIZARE%20SPITAL.pdf) | confirmed |
| ICSI Rm. Valcea (RO) | EU-funded project financing contract signed (G 2024-81692) | 2024-11-13 | 2026-08-18 | [2024-11-21](https://agerpres.ro/2024/11/21/eu-investment-minister-ro-hydrohub-green-green-hydrogen-project---a-success-story-for-any-country-a-model---1390752) | partial |
| Mesto Trebisov (SK) | ERDF non-repayable grant agreement signed (MZP-PSK-401202F989) | 2026-06-19 | 2026-10-02 | [approx. 2025-12-08 (council session, fro](https://www.trebisov.sk/userimages/files/msz_materialy/2025/19/msz_2025_19_14.pdf) | partial |
| Victor Babes institute / ROGEN (RO) | EU-funded research project contract signed (96006 / 17.12.2024, SMIS 3 | 2024-12-17 | 2026-06-09 | [2025-10](https://rogen.umfcd.ro/wp-content/uploads/2025/10/Anunt-concurs-Asistent-Cercetare-Stiintifica_Rogen_IVN.pdf) | partial |
| Ayuntamiento San Andres del Rabanedo (ES) | JGL approved inclusion of investments in Fondo de Cooperacion Economic | 2026-03-17 | 2026-09-23 | [2026-10-15](https://www.diariodeleon.es/leon/261015/2100243/alfoz-teme-hachazo-energetico-invierno-blinda-cielos-solares.html) | partial |

### R4 - Trigger chains: one quoted trigger -> several tenders (found by the miner)
- **Rule:** when a tender's documents quote a trigger reference (funding contract no., grant agreement no., council decision no.) and the same buyer has more work under that reference, the first tender warns of the next ones.
- **Measured:** 11 chains covering 24 tenders; 13 later tenders were preceded by a sibling citing the same reference; in 5 chains the warning came 30+ days ahead. Small N: a proof of concept, not a measured rate.
- **Supplier play:** when you see the first tender of a funded project, read its funding reference and budget, and prepare for the remaining lots before they are published.

| reference | buyer | trigger | first tender | later tenders | max lead after first |
|---|---|---|---|---|---|
| 22882/2025-3/OP | Fakultní nemocnice Motol a Homolka | merger of predecessor hospital into buyer by minis (2025-12-31) | 2026-07-01 [Plicní ventilátory nejvyšší třídy](https://tenderarena.cz/profil/fnmh) | 2026-08-19; 2026-09-02 | 63 |
| 20/C01-I01/2025 | Unidade Local de Saúde do Algarve,  | national recovery plan (PRR) funding call for radi (2025) | 2026-06-11 [Aquisiçao equipamentos Salas Radiologia](https://files.diariodarepublica.pt/cp_hora/2026/06/111/419963931.pdf) | 2026-06-11; 2026-07-09 | 28 |
| 10/2017/1 | Keski-Savon Jätehuolto liikelaitosk | environmental permit amendment for changed operati (2017) | 2024-08-27 [Riikinnevan bio- ja kiertotalousterminaalin kentän rakentaminen](https://www.hankintailmoitukset.fi/fi/public/procedure/9516/enotice/13278/) | 2025-06-26 | 303 |
| 146-2022 | Helse Sør-Øst RHF | regional health board approved hospital project pr (2022-12-16) | 2026-07-02 [Prekvalifisering 9430 Uttakssentraler - Nye Aker og Nye Rikshospitalet](https://doffin.no/en/Notice/Details/2026-111873) | 2026-09-01 | 61 |
| CEF-T-2024-CORECOEN | Dyrektor Urzędu Morskiego w Szczeci | EU CEF grant agreement signed for the project (2025-09-23) | 2026-05-13 [Polska – Roboty w zakresie budowy dróg wodnych – Zaprojektowanie i wykonanie robót budowla](https://ted.europa.eu/en/notice/-/detail/327958-2026) | 2026-06-22 | 40 |
| 06/C01-I04/2025 | Unidade Local de Saúde do Tâmega e  | PRR funding call (Aviso Convite) for hospital equi (2025) | 2026-05-06 [Portugal – Equipamento médico – AQ Eletrobisturis, Mesa Jackson, Gamma PRO STD + Tablet e ](https://ted.europa.eu/en/notice/-/detail/311455-2026) | 2026-06-05 | 30 |
| RE-C01-I04 | Unidade Local de Saúde do Algarve,  | national recovery plan (PRR) funding call for heal (2025) | 2026-06-11 [Aquisiçao equipamentos Salas Radiologia](https://files.diariodarepublica.pt/cp_hora/2026/06/111/419963931.pdf) | 2026-07-09 | 28 |
| 264/2025 | Fakultní nemocnice Ostrava | national cybersecurity authority designated hospit (2026-02-05) | 2026-09-17 [„Bronchoskopické vybavení - kompletní systém bronchoskopické věže EBUS, rEBUS“](https://tenderarena.cz/profil/FakultninemocniceOstrava) | 2026-10-07 | 20 |
| CZ.02.02.01/00/23_023/0008982 | Západočeská univerzita v Plzni | ERDF project registered under 2023 call (ERDF KVAL (2023) | 2026-09-08 [ERDF KVALITA ZČU - Laserové zařízení pro velmi přesné řezání tenkých elektrotechnických pl](https://zakazky.zcu.cz/contract_display_8248.html) | 2026-09-18 | 10 |
| 01/2025 | Metsähallitus | data platform project roadmap (2024-06) | 2026-04-22 [Suomi – Tietotekniset palvelut: neuvonta, ohjelmistojen kehittäminen, Internet ja tuki – I](https://ted.europa.eu/en/notice/-/detail/275892-2026) | 2026-04-30 | 8 |

## Radar: next re-tenders (top 20 by priority)

| priority | window | country | buyer | contract | incumbent | bids | ends | window opens |
|---|---|---|---|---|---|---|---|---|
| 4 | open now | CZ | Národní agentura pro komunikační a infor | [Rámcová dohoda na zajištění podpory a rozvoje infrastruktury DWDM sítě včetně nákupu hardw](https://ted.europa.eu/en/notice/-/detail/291824-2026) | TTC MARCONI s. r. o. | 1.0 | 2027-03-03 | 2026-04-28 |
| 4 | open now | SE | Kristianstads kommun | [Multi-function printer (MFP) och skrivare 2026](https://ted.europa.eu/en/notice/-/detail/535816-2026) | 2printit AB | 1.0 | 2027-03-05 | 2026-08-03 |
| 4 | open now | IE | Health Service Executive (HSE) | [HSE 27849 Contract Modification to the Contract for the Hospital Medicines Management Syst](https://ted.europa.eu/en/notice/-/detail/732018-2026) | System C Healthcare | 1.0 | 2027-03-11 | 2026-10-22 |
| 4 | open now | SE | Lunds universitet | [Amplified femtosecond laser system](https://ted.europa.eu/en/notice/-/detail/850536-2025) | LIGHT CONVERSION, UAB | 1.0 | 2027-03-18 | 2026-03-18 |
| 4 | open now | SE | Trafikverket Myndighet | [Utmatningstransformatorer 800-1250 KVA](https://ted.europa.eu/en/notice/-/detail/795631-2026) | Kyte Powertech Ltd | 1.0 | 2027-03-21 | 2026-11-16 |
| 4 | open now | SE | Söderhamns kommun | [Läkemedelsautomater - Gävleborg](https://ted.europa.eu/en/notice/-/detail/455931-2026) | Evondos AB | 1.0 | 2027-03-31 | 2026-07-02 |
| 4 | open now | ES | CONSORCI HOSPITAL CLÍNIC DE BARCELONA (H | [2025-114 Suministro de la infraestructura y del licenciamiento necesario para desarrollar ](https://ted.europa.eu/en/notice/-/detail/805942-2025) | AVVALE ESPAÑA, S.L.U. | 1.0 | 2027-03-31 | 2026-03-31 |
| 4 | open now | SE | Strålsäkerhetsmyndigheten | [Stöttning av Atomremontservice i Ukraina](https://ted.europa.eu/en/notice/-/detail/235015-2026) | Sqc Swedish Qualification Centre AB | 1.0 | 2027-04-16 | 2026-04-16 |
| 4 | open now | SE | Region Blekinge | [Livsmedel - Färsk mjölk och mjölkprodukter 2025](https://ted.europa.eu/en/notice/-/detail/82899-2026) | Arla Foods AB | 1.0 | 2027-04-30 | 2026-04-30 |
| 4 | open now | CZ | Národní agentura pro komunikační a infor | [Rámcová dohoda na podporu provozu a rozvoje informačních systémů](https://ted.europa.eu/en/notice/-/detail/304131-2026) | Aricoma Systems a.s. | 1.0 | 2027-05-29 | 2026-05-29 |
| 4 | open now | CZ | Národní agentura pro komunikační a infor | [Služby MS Enterprise Agreement](https://ted.europa.eu/en/notice/-/detail/537467-2026) | T-Mobile Czech Republic a.s. | 1.0 | 2027-05-30 | 2026-08-04 |
| 4 | open now | DE | Landeshauptstadt Wiesbaden - Der Magistr | [Coaching von Bedarfsgemeinsch.](https://ted.europa.eu/en/notice/-/detail/606278-2026) | BauHaus Werkstätten WIesbaden | 1.0 | 2027-05-31 | 2026-09-03 |
| 4 | open now | IE | Competition and Consumer Protection Comm | [The Provsion of Contact Management Services](https://ted.europa.eu/en/notice/-/detail/187383-2026) | Fexco Limited | 1.0 | 2027-07-25 | 2026-07-25 |
| 4 | open now | IT | AISA IMPIANTI SPA | [PROCEDURA APERTA PER L’AFFIDAMENTO DELL’APPALTO PER IL SERVIZIO DI TRASPORTO E SMALTIMENTO](https://ted.europa.eu/en/notice/-/detail/149215-2026) | AUTOTRASPORTI TRANSFER DI FERRARI ANDREA | 1.0 | 2027-07-31 | 2026-07-31 |
| 4 | open now | CZ | Ministerstvo vnitra ČR | [3.000 souprav protiúderových přileb s ochrannou maskou na rychloupínání](https://ted.europa.eu/en/notice/-/detail/751711-2026) | EuroFire, spol. s r.o. | 1.0 | 2027-08-05 | 2026-10-29 |
| 4 | open now | BG | Министерство на отбраната | [„Извършване на техническа поддръжка на Система за гласови комуникации (Voice Communication](https://ted.europa.eu/en/notice/-/detail/639505-2026) | БАЛКАНТЕЛ ООД | 1.0 | 2027-08-18 | 2026-09-17 |
| 4 | open now | SE | Luleå tekniska universitet | [Konsulttjänster IOT SOS SOA (Eclipse Arrowhead Framework)](https://ted.europa.eu/en/notice/-/detail/8020-2026) | Thingwave AB | 1.0 | 2027-08-25 | 2026-08-25 |
| 4 | open now | SE | FMV | [Advanced Center for Experimentation & Simulation (ACES)](https://ted.europa.eu/en/notice/-/detail/469698-2026) | Lockheed Martin Global Inc | 1.0 | 2027-08-31 | 2026-08-31 |
| 4 | open now | NL | Provincie Drenthe | [Onderhandelingsprocedure zonder aankondiging inhuur](https://ted.europa.eu/en/notice/-/detail/851424-2025) | Maandag Managed Services B.V. | 1.0 | 2027-08-31 | 2026-08-31 |
| 4 | open now | BG | УНИВЕРСИТЕТСКА МНОГОПРОФИЛНА БОЛНИЦА ЗА  | [Вътрешен конкурентен избор: "Доставка на лекарствени продукти за нуждите на УМБАЛ "Св. Ива](https://ted.europa.eu/en/notice/-/detail/511874-2026) | ФАРМНЕТ ЕАД | 1.0 | 2027-09-12 | 2026-09-12 |