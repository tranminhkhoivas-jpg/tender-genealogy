# Tender Genealogy (team milk, PromptHack 05, Viran challenge)

A tender often tells you where it came from: we learn which public events come before a purchase and watch for them before the next tender appears.

- **Demo page (live):** https://tranminhkhoivas-jpg.github.io/tender-genealogy/ (`docs/index.html`, one self-contained page; numbers read from `viran-tender/evidence/` by `viran-tender/src/demo_page.py`)
- **Demo video (148 s, captioned, with sound):** https://tranminhkhoivas-jpg.github.io/tender-genealogy/demo-final.mp4
- **Slides:** https://tranminhkhoivas-jpg.github.io/tender-genealogy/slides.pdf
- **Write-up:** [`viran-tender/WRITEUP.md`](viran-tender/WRITEUP.md) · hub fields: [`viran-tender/HUB.md`](viran-tender/HUB.md) · demo script: [`viran-tender/DEMO.md`](viran-tender/DEMO.md) · run: [`viran-tender/RUN.md`](viran-tender/RUN.md)

## What is in this repository, and what is not

- The code (`viran-tender/src/`), the evidence CSVs every number is checked against (`viran-tender/evidence/`), and the outputs (`viran-tender/out/`: the demo page, the scored ledgers, the sealed forecasts of 28 Nov 2026 and their calendar file).
- **Not included:** the Viran dataset (`hf/`, the judges' own data on Hugging Face, research-use terms; `viran-tender/ACCESS.md` says how to download it) and the raw API answer cache (`cache/`, about 4.5 GB). Both stay out on purpose: Viran data is for hackathon and research use only.
- To run the keyless demo offline (`python viran-tender/run.py --fast`, claim check 0 problems), use the judges zip submitted on the hub: it holds this code plus the cache files that run reads.

The project's own README follows in [`viran-tender/README.md`](viran-tender/README.md).
