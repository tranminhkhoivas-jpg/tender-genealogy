# How to run the Viran entry

Needs Python 3.11 with `pandas pyarrow duckdb huggingface_hub requests` (plus `pypdf` for the full run's P1 plan step, which reads Polish plan PDFs from the keyless BZP API), and the Viran dataset in `viran-tender/hf/data/` (see `ACCESS.md`). No API key is needed for the demo: `--fast` reuses the LLM answers saved in `viran-tender/cache/` (keep that folder when copying the project). Only a full rebuild with new LLM calls needs `OPENROUTER_API_KEY`, read from the environment or from the project root `.env`.

Demo (reuses built evidence, about 40 s):

    python viran-tender/run.py --fast

Full rebuild (reads all 55k tender documents, then LLM pass; cached after first run):

    python viran-tender/run.py

The last step, `src/check_claims.py`, recomputes 157 headline phrases (including the P1 and P2 plan shares and the supplier-brief counts read from `out/supplier_33_all.md`) and the rule-card numbers in WRITEUP.md, DEMO.md and HUB.md from `evidence/` (and the LLM cost from `cache/`), checks that every percentage in the docs sits inside one of those recomputed phrases, and fails if any text drifted from the data.

Output: `viran-tender/out/report.md` (rule cards, dated proof cases with URLs, re-tender radar). Raw evidence: `viran-tender/evidence/`.

Supplier watchlist (CPV prefixes, then countries or `all`; no LLM, seconds):

    python viran-tender/src/supplier_brief.py 33 all

Output: `viran-tender/out/supplier_<cpv>_<countries>.md` (open and upcoming re-tender windows, signal types seen before past tenders in those CPVs, dated examples, failed tenders of the last 60 days on TED with relaunch status; that section needs network the first time, then reads `cache/`). `run.py` writes the default demo for CPV 33 in all countries (the file the docs quote).

Pack for judges: `python viran-tender/src/pack.py` runs the fast demo once, records which cache files it reads, and writes `viran-tender/viran-tender_judges.zip` (about 8 MB: no `hf/`, no `.env`, only those cache files plus the LLM answers). On a fresh unzip, after downloading the dataset into `viran-tender/hf/data/` (ACCESS.md), `python viran-tender/run.py --fast` gives the same numbers with no API key and no network. Without that cache the miner falls back to the saved `evidence/label_map.json`, but the supplier brief would ask TED live and its counts would move.

**Score the sealed predictions later.** `python viran-tender/src/score_sealed.py [YYYY-MM-DD]` checks that `out/predictions_2026-11-28.md` still has its published sha256, asks TED (keyless, needs network) for each part B window's same-class call since 29 Nov 2026, and writes `out/scoreboard_<date>.md`.
