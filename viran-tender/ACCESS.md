# Viran agent: access (Phase 0, verified 2026-11-28 by claude-opus-5-5 via Claude Code)

Keys live in the project root `.env`. Names only here, never values. Load them in code from `.env`; never print or log them.

| Source / service | How it is reached | Env var | Verified | How verified |
|---|---|---|---|---|
| Viran HF dataset `viran-ai/win-before-the-tender-drops` | `huggingface_hub.hf_hub_download(..., repo_type='dataset', token=HF_TOKEN, local_dir='viran-tender/hf')`; files already local: `viran-tender/hf/data/notices.parquet` (56,160,909 B, 28,524 notice rows), `viran-tender/hf/data/documents.parquet` (258,233,200 B, 55,393 document rows), `viran-tender/hf/README.md` | `HF_TOKEN` (read role) | yes, 2026-11-28 | full download + row count. Terms accepted by user (research only, no outreach with personal data). Folder is gitignored (`viran-tender/.gitignore`). |
| TED API v3 (all EU above-threshold notices) | POST `https://api.ted.europa.eu/v3/notices/search`, JSON body `{query, fields, limit}` (expert query syntax) | none | yes, 2026-11-28 | search for Finnish PINs returned notices |
| Hilma (Finnish national portal, incl. below-threshold) | POST `https://api.hankintailmoitukset.fi/avp/eformnotices/docs/search` (eForms index, 164,073 docs) and `/avp/notices/docs/search` (old index, 105,737 docs); Azure Search body e.g. `{"search":"*","top":1,"count":true}`, header `Ocp-Apim-Subscription-Key` | `HILMA_API_KEY` | yes, 2026-11-28 | both returned 200 with counts |
| OpenRouter (AI calls in our code) | POST `https://openrouter.ai/api/v1/chat/completions`, `Authorization: Bearer <key>` | `OPENROUTER_API_KEY` | yes, 2026-11-28 | access ping with `anthropic/claude-haiku-4.5` answered "OK"; key limit 30 USD, 0 used at check. The miner itself calls `anthropic/claude-haiku-5.5` (`src/miner_llm.py`, MODEL) |
| Claude in Chrome (user's real Chrome) | `mcp__claude-in-chrome__*`, device "Browser 1"; user logged in to Hugging Face there | none | yes, 2026-11-28 | listed as connected, opened and closed own tab |
| Built-in browser | `mcp__Claude_Browser__*` | none | available (not opened yet) | tools loaded |
| agent-reach | `agent-reach` CLI | none | yes, 2026-11-28 | `doctor`: web (Jina Reader), RSS, YouTube, V2EX ok; Reddit/X/LinkedIn not set up; exa search warn |
| Python stack | pandas, pyarrow, duckdb, huggingface_hub, requests (Python 3.11.9) | none | yes, 2026-11-28 | imports OK |

## Public, no access needed (to be used)
EU CORDIS / Kohesio (EU-funded projects), municipal council minutes and decisions (Finnish cities publish via Dynasty/CloudNC sites), building permits (Lupapiste, city open data), national budgets, company registers (PRH YTJ open API), news and RSS.

## Not set up (fallback if needed)
- Reddit / X reading via agent-reach: user said done in Chrome; not verified by an actual read. Optional, low priority.
- Any later need goes to `viran-tender/NEEDS-FROM-USER.md` and a `viran-info-user-*` board post.

## Known limits
- Auto mode classifier once blocked a harmless combined shell command; split commands if that happens.
- duckdb installed version: relations have no `fetchone()`; use `.fetchall()`.
