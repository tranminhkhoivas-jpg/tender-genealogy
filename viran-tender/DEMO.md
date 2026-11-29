# Tender Genealogy - demo script (Viran, The Hub)

Open before the demo: `out/demo.html` in a browser (one page, five panels, no install; open its official links in tabs beforehand). If the page will not open: `out/backup/demo.png` (the whole page in one image) or `out/demo.mp4` (90 s, captioned). A terminal in the project root is needed only for the extras.

## The 4-minute script (about 550 spoken words; scroll one panel per step)

**Open (15 s), page title.** "By the time a tender is published, the spec is written. The official warning, the prior information notice, came before only 19% of 300 random TED calls, and in the Viran dataset's PIN -> call pairs it came only 71 days ahead. So we asked a different question: where does each tender come from?"

**Panel 1, Poland (45 s).** "A Polish tender names its parent. 80% of Polish national calls cite their plan line, public a median 49 days before the call. Here is one. On 15 January 2026 the town of Lubawa put a line in its public procurement plan: a PLN 520,000 civil-defence generator. The tender came on 4 August 2026, 201 days later, and it cites that line. Both links are official; click them. Read forward, 63% of 368 plan lines became a call. The rule: a plan line with no call yet is a tender to prepare for."

**Panel 2, Italy (45 s).** "In Italy most of these contracts never become a tender at all. 96% of the contracts after a PNRR project code were direct awards, and the project code was on OpenCUP's public list a median 207 days before the contract. A school in Catanzaro generated this project code on 10 January 2024. Its first contract came on 10 July 2024, 182 days later: a direct award, in ANAC's own open data. A supplier who waited for a tender never saw one. A supplier who watched project codes had six months to get known to that school."

**Panel 3, the miner (35 s).** "We found those registries by reading, so we let the documents find them. A miner read the documents of 5,877 tenders and ranked every ID format by how many buyers print it. Without being told, it put the Italian project code and the Polish plan line at rank 1, and surfaced new ones. We checked one, Greek KIMDIS requests, in their own open data: public before the tender in 85% of 72 cases (median 13 days)."

**Panel 4, track record (45 s).** "Did it work last time? We ran the same rules as of 1 September 2026, on data visible then: 34% of the open plan lines and 20% of the open windows came true by 28 Nov 2026, against 6% placebo. Here are the newest hits, for example a care home in Legionowo whose planned food supplies got their call on 27 November. Every forecast is scored with its URL in the ledger file. The honest limit: the windows say who buys again, not exactly when."

**Panel 5, sealed forecast (40 s).** "This tender does not exist yet. The social-care centre in Sokółka plans PLN 2,272,720 of specialist home care for the fourth quarter; on 28 November 2026 there was no call. It is one of 19 Polish plan lines and 97 open re-tender windows in a sealed file. Its sha256 is in our hub submission, so the list cannot change. Part A settles on 31 March 2027, and one command scores it with every hit's URL. Judge us on that."

**Close (15 s).** "Every number on this page links to a source row, and the run fails if the write-up drifts from the data. A tender often tells you where it came from. We watch the parents."

## If they give more time
1. **Run it live (40 s).** `python viran-tender/run.py --fast` (about 40 s, no API key needed). While it runs: "Every number in the report is computed from files in `evidence/` that hold source URLs."
2. **Family tree of a notice (45 s).** `python viran-tender/src/g1_genealogy.py 366330-2026` prints a Polish police patrol-van call and its ancestors, first the same buyer's contract for the same marked patrol vans (awarded 14 Aug 2025, 532691-2025), ending 19 Dec 2026, so its re-tender window opened 19 Dec 2025, 160 days before the call. Offer the judges to type any TED notice number from their own feed, with the honest line: "of 300 random TED calls, 19% had a PIN; beyond those, the new rules add 12% more, against 2% placebo." (Needs network for a new number; answers are cached.)
3. **Supplier watchlist and calendar (60 s).** `python viran-tender/src/supplier_brief.py 33 all` -> `out/supplier_33_all.md`: 104 CPV 33 contracts (medical equipment, pharmaceuticals, personal care) to prepare for, 27 open now, single-bid incumbents flagged, a "live on TED" column that names the buyer's new call so you can judge it (e.g. Aarhus: the dental units contract, but the call out on 11 Nov is for transfer platforms, marked "same CPV class only"), then the signal types to watch with lead times, then CPV 33 procedures that failed with no winner in the last 60 days (88 of the newest 90 not relaunched yet). Then the calendar: `out/watchlist_2026-11-28.ics` imports into Outlook or Google; every sealed forecast is an event with its official link, and each window has an alarm 30 days before it closes.

## Likely questions
- **"How good is the expiry radar?"** 60% of ended TED contracts (151) were followed by the same buyer's call in the re-tender window, against 16% placebo. On 28 Nov 2026, 33% of the windows open then already had that call, against 10% placebo. It says who buys again; it does not show that the end date sets the timing (next answers).
- **"Your slide's example: a new building means equipment next. Did you test it?"** Yes, on TED: 155 building-works awards against 156 other awards, the same buyers' calls 6-30 months later; furniture showed 1.09x the control, no real lift at buyer and CPV-division level (`evidence/c1_cascade.json`). Matching the same building needs a project id, which is why the rules that work follow cited IDs (plan lines, project codes). Equipment likely comes after the building, often later than our 12-month files see.
- **"Show one live expiry case?"** "Region Stockholm buys SEK 600 million of blood-sampling supplies under a contract that ends on 1 May 2027. On 28 Nov 2026 TED showed only a supplementary purchase under the old contract (28 Oct 2026, published under the unit's new name), not the new tender. For buyers this active, the rule was right 81% of the time in our backtest, against 27% placebo. The award notice says the contract can be renewed, so the buyer may extend instead; either way, a supplier who knows this now can talk to the buyer before the decision. A buyer this active buys that class often anyway, so the rule tells you who is likely to buy; the date is a guide." (Source: `evidence/r2_radar.csv`, award https://ted.europa.eu/en/notice/-/detail/835775-2025; the supplementary purchase is https://ted.europa.eu/en/notice/-/detail/747618-2026, titled "Blodprovtagningsartiklar 2025 SLL412 Tilläggsupphandling 2".)
- **"Some radar rows are direct awards of patented drugs. Can anyone bid?"** "Often not. 5 of the 720 radar rows say direct award in the title, all Finnish, for example the Spinraza and Columvi drug purchases. The radar has no procedure field, so that is a lower bound. For those rows the signal tells you the buyer is likely to buy again, not that the purchase will be open to competition."
- **"Isn't the trigger date taken from the tender itself?"** Yes, which is why we checked the top 12 online: 5 have an independent public page dated before the tender, 1 shows the exact trigger. Funder lists and council registers are the sources to watch; the cards name them.
- **"Is any miner card proven, or only R2?"** Yes: the "earlier tender failed" card was tested on TED. A procedure that ends with no winner is re-tendered for the same object within 180 days in 36% of 259 cases, vs 17% after a successful award and 2% placebo, median 29 days. The miner found the rule; TED confirmed it.
- **"Does the contract end cause the call?"** Not shown: for 44 contracts that ran 2+ years, the same buyer called the same class just as often in the same-length window one year earlier (55% vs 55%; 16% vs 16% with matching titles, `src/r2d_time_placebo.py`). The radar names who buys this class again; the timing comes from the buyer's habit as much as from the end date.
- **"Is 60% just big buyers buying a lot?"** No: buyers with under 20 calls in the window show 27% vs 7% placebo.
- **"Is there a signal that names the exact tender?"** In Poland, yes: 80% of 4,876 national calls cite their own line in the buyer's public procurement plan, and in 150 random cases that line was public a median 49 days before the call (33% at 90+ days); 61% were already in the plan's first version, a median 84 days ahead. Example: Lubawa's plan of 15 Jan 2026 lists civil-defence equipment, 520,000 PLN, planned Q4; the tender came 4 Aug 2026 (`evidence/p1_plan_cases.csv`, each row links both PDFs). Italy is close: 30% of Italian tenders with documents cite a CUP project code, registered a median 514 days before the tender; a CUP names a project, which can need several tenders (example in `out/report.md` > P3: a nursery school furniture project, CUP registered 13 Feb 2026, tender 22 Jul 2026, both official pages).
- **"Does the Italian registry work forward, not only looking back?"** Yes, tested on OpenCUP's February 2024 list and ANAC's contract files: of 14,055 PNRR purchase projects registered on OpenCUP from Nov 2023 to Jan 2024, 39% got a contract code (CIG) citing them within the following 12 months, a median 250 days after registration, while none of the 52,054 grant projects did (a sanity check: grants need no contract); 94% of those first contracts were direct awards, so the project code was the only public signal before the money was spent, and only 0.9% of the projects led to an open call a supplier could bid on (14% for projects of EUR 5M+). Counting all 9,682 contracts that followed, not only the first, 96% were direct awards; counted from OpenCUP's public list, not registration, the median lead is 207 days. The value is knowing the buyer and the project before a direct award. In Italy the warning is the project, not a call. One case from `evidence/p4_cup_cases.csv`: a school in Catanzaro registered project code H64D23002450006 (teacher training, EUR 79,396) on 10 Jan 2024; its first contract, B2658E59FF, came on 10 Jul 2024, 182 days later, a EUR 64,500 direct award (project page: https://www.opencup.gov.it/portale/web/opencup/home/progetto/-/cup/H64D23002450006, 'Data di generazione 10/01/2024', checked 28 Nov 2026; contract date from ANAC's open-data CIG file for July 2024). A training firm that watched the project codes had six months to get known to that school; one that waited for a tender never saw one.
- **"Is it the exact contract?"** Not always: hits include sibling purchases of the same kind, and extensions are invisible on TED. The claim is "this buyer will buy this again in the window".
- **"Couldn't you have tuned the rules to history?"** The backtests use a placebo for that, and the forecast is also put on record: `out/predictions_2026-11-28.md` lists every open plan line and re-tender window the rules called on 28 Nov 2026, each with the date it settles and the rate we expect. Its sha256 is in the hub submission, so the list cannot change afterwards. Judge us on the share that comes true. What did that look like last time? We replayed the same rules as of 1 Sep 2026: 34% of the open plan lines and 20% of the open windows came true by 28 Nov 2026, against 6% placebo (`out/ledger_2026-09-01_scored.md`).
- **"What is AI and what is not?"** Keyword lexicon and arithmetic are plain code; the LLM (Claude Haiku 5.5) only extracts quoted, dated triggers (no quote, no trigger) and names the types. The label -> type map is saved for audit.

## How it fits together
```mermaid
flowchart LR
  A[Viran dataset<br>12,850 procedures<br>55k documents] --> B[Stage A<br>multilingual lexicon<br>passages with trigger + year]
  B --> C[Stage B LLM<br>verbatim quote + date<br>479 triggers]
  C --> D[Stage C LLM<br>16 rule cards M1-M16]
  C --> E[R4 trigger chains]
  A --> F[R1 PIN -> call<br>351 pairs]
  A --> G[R2 expiry radar<br>720 contracts]
  T[TED API full history] --> H[R1b PIN rate 19%]
  T --> I[R2 backtest 60% vs 16%<br>live check 33% vs 10%]
  G --> I
  D --> R[out/report.md]
  E --> R
  F --> R
  H --> R
  I --> R
  P[BZP procurement plans<br>Poland] --> Q[P1 plan line -> call<br>80% cite, median 49 days]
  Q --> R
  A --> P3[P3 cited IDs<br>Italy CUP, median 514 days]
  P3 --> R
  A --> P5[P5 ID-shape miner<br>registries found by the documents]
  P5 --> R
  T --> TP[R2 time placebo<br>same class a year earlier]
  TP --> R
  T --> GG[G1 genealogy<br>beyond the PIN 12% vs 2% placebo]
  GG --> R
  G --> S[supplier_brief.py<br>watchlist per CPV + country]
  D --> S
```
