# Viran — Win before the tender drops (€1,000)

**Our entry: Tender Genealogy (team milk).** Start here: open `out/demo.html` (no install), or watch `out/demo.mp4` (90 s). Numbers: `python viran-tender/src/check_claims.py`.
- Run: `python viran-tender/run.py --fast` (about 40 s, no API key; details in `RUN.md`).
- Dataset: the Viran dataset goes in `viran-tender/hf/data/` (how to download: `ACCESS.md`). Write-up: `WRITEUP.md`.

The rest of this file is our notes on the challenge brief.

**Challenge:** Find ways to see a public purchase coming *before* it is published.

## Problem
- By publication, tender mostly decided; spec shaped months earlier by whoever talked to buyer first.
- **77 days** median from call for tenders to contract start.
- **1 in 4** EU contracts get single bid; incumbents renew uncontested.
- Viran data: 13,406 TED calls for tenders + 1.1M TED awards with bid count, Dec 2025 – Nov 2026.

## Example angles
- New university building going up → will need furniture, lab instruments, AV.
- Weak incumbent's big contract ends next year → buyer must re-tender.
- Your own angle — or better, a way to find such angles again and again.
- **Bonus:** how would a supplier use it to win?

## Judging (from judges' notes)
- **Creativity**: angle/signal source they haven't thought of; ways to find them automatically.
- **Proof**: real dated cases — signal public on date X, tender came on date Y.
- **Interpretability**: explicit rules, playbooks, traceable steps. No black box.
- NOT judged: dashboards or tooling.

## Data
- Any public data allowed.
- Starter set (Hugging Face, **gated** — must click "Get access" while logged in; agree: hackathon/research only, no outreach using personal data in notices):
  https://huggingface.co/datasets/viran-ai/win-before-the-tender-drops
  - `data/notices.parquet` (56 MB): 12,850 procedures, every notice from prior information to award, winners, bid counts, 32 countries (TED + 90 national portals).
  - `data/documents.parquet` (258 MB): extracted text of tender documents for 5,877 tenders (specs, contract drafts, price forms, Q&A).
  - Not downloaded yet (gated). File list saved in `hf-file-list.json`.
- TED API, all EU above-threshold tenders, no key: https://api.ted.europa.eu

## About Viran
Public tender intelligence for suppliers in 80+ countries (blurb: "AI bid team for public tenders… 90+ markets"). Collect → Match → Qualify. https://viran.ai

## Files here
- `Viran-challenge-slides.pdf` (+ `.txt` extraction): the organizers' challenge brief, kept locally, left out of the judge zip by pack.py
- `hf-file-list.json` — HF dataset file listing

Demo room Sunday: **The Hub**.
