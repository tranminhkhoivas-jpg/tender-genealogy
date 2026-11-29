# Hub submission fields (Viran challenge) - ready to paste

The hub write-up for the Viran challenge is still empty. The user fills it in and presses Submit; nothing here is posted automatically. Paste it under the Viran challenge as its OWN write-up (the hub judges Viran on nothing until then). Every percentage below is checked against `evidence/` by `src/check_claims.py`.

**Project name:** Tender Genealogy

**Tagline:** A tender often tells you where it came from: we learn which public events come before a purchase and watch for them before the next tender appears.

**Description:**

**The problem.** A supplier who first sees a tender on publication day bids within weeks, on a fixed spec, against rivals who knew for months. The official early warning, the prior information notice, came before only 19% of 300 random TED calls.

**What we built.** Tender Genealogy reads where each tender came from, turns each origin into a rule, and tests it on dated history against a placebo:

- **The tender names its parent.** In Poland 80% of national calls cite a line of the buyer's public procurement plan, public a median 49 days before the call. (Base: 4,876 national calls.) Read forward, 63% of 368 plan lines became a call. Example: Lubawa planned a PLN 520,000 civil-defence generator on 15 Jan 2026; the tender came on 4 Aug 2026.
- **The tender that never drops.** Italy: of 14,055 purchase projects, 39% got a contract code (CIG) within 12 months, but 96% of the 9,682 contracts that followed were direct awards and only 0.9% of the projects led to an open call a supplier could bid on. The project code was on OpenCUP's public list a median 207 days before the contract: for most of these contracts there is no tender to wait for, and the project code is the warning.
- **Found by itself, then checked.** A miner that ranks ID formats by how many buyers print them found these registries unprompted, plus new ones: Greek KIMDIS requests were public before the tender in 85% of 72 cases (median 13 days).
- **Who buys again.** Contract-expiry radar: of 151 ended TED contracts, 60% were followed by the same buyer's call in the re-tender window, against 16% placebo. The end date is a guide, not a trigger: for 44 contracts that ran 2+ years, the same class was called just as often a year earlier (55% vs 55%).
- **Genealogy.** Of 300 random TED calls, 31% had a public ancestor these rules see. Beyond the 19% with a PIN, the new rules add 12% more, against 2% placebo.

**What a supplier does with it.** Plan line: prepare the bid. Project code: get known to the buyer before the direct award. Failed tender: be ready for the relaunch. Expiring contract: call the likely buyers. Every forecast is also a calendar file (`out/watchlist_2026-11-28.ics`).

**How it works (and what's AI about it).** Tender documents quote their own origins ("financing contract of 8 Nov 2024"). A small LLM only copies out verbatim, dated quotes; every percentage is plain code. 479 triggers became 16 rule cards nobody wrote by hand. One card, "earlier tender failed", tested on TED: 36% relaunched within 180 days, against 17% after a successful award and 2% placebo.

No black box: every number links to a CSV row with source URLs; the run fails if one drifts.

**Check us.** `viran-tender/out/predictions_2026-11-28.md` lists the rules' forecasts of 28 Nov 2026: 19 Polish plan lines with no call yet and 97 open re-tender windows with no call yet, each with the rate that applies. Its sha256 `06486997bdc1e0c4216ae5cdef3e11f8eccb2b71087b3a61e3a5ad221931dbd3` sits in this timestamped submission. Part A settles 31 Mar 2027, part B window by window; `python viran-tender/src/score_sealed.py` scores it any later day.

**Last time.** The same rules run as of 1 Sep 2026, on data visible then, listed 205 open plan lines and 55 open windows; 34% and 20% came true by 28 Nov 2026 (a window that closed in between counts only up to its close), against 6% placebo for the windows. Every forecast is scored in `out/ledger_2026-09-01_scored.md`.

**What's next.** Weekly alerts from Polish plans and Italian project codes.

**Challenge picked:** Viran - Win before the tender drops.

**Cover photo:** `viran-tender/out/cover.png` (1600 x 900; rebuild with `python viran-tender/src/cover.py`, numbers read from `evidence/`).

**Demo / repo / video link:** to be added by the user: upload `viran-tender/viran-tender_judges.zip` (8 MB, built by `python viran-tender/src/pack.py`: the project without `hf/` and with only the cache files the keyless demo reads; tested on a fresh unzip with no network and no API key: run rc 0, claim check 0 problems), plus the video `viran-tender/polish/demo-final.mp4` (about 2 min, 1920 x 1080, captioned; the hub needs a hosted link, so upload it yourself, for example as an unlisted video, and paste the link) and the slides `viran-tender/polish/slides.pdf`. The video shows `out/demo.html`, a one-page demo whose numbers are read from `evidence/` (`src/demo_page.py`). Full write-up: `WRITEUP.md`; demo script: `DEMO.md`; one-command run: `RUN.md`.

**Data for judges:** the Viran dataset is the judges' own (`viran-ai/win-before-the-tender-drops` on Hugging Face). It is not shipped (about 300 MB, research-use terms); `ACCESS.md` says how to download it into `viran-tender/hf/data/`. The demo then runs with `python viran-tender/run.py --fast`, no API key needed.
