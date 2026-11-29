"""One command for the whole entry: python viran-tender/run.py [--fast]

--fast: skip the slow document passes and reuse evidence/ files already built
(the demo path). Without it, every stage runs; LLM and TED calls are cached in cache/.
"""
import subprocess, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
fast = "--fast" in sys.argv
steps = ["r1_pin.py", "r2_expiry_radar.py"]
if not fast:
    steps += ["r1b_pin_rate_ted.py", "r2b_backtest.py", "r2d_time_placebo.py", "r2c_live_check.py", "m14_failed_backtest.py", "p1_plan_citations.py", "p2_plan_forward.py", "p3_cited_ids.py", "p4_cup_forward.py", "p5_id_shapes.py", "p6_kimdis_req.py", "g1_genealogy.py", "miner_snippets.py", "miner_llm.py"]
steps += ["ledger.py", "miner_rules.py", "miner_chains.py", "report.py", "demo_page.py", "watch_ics.py", "supplier_brief.py", "check_claims.py"]  # supplier_brief default demo: CPV 33, all countries (the numbers the docs quote)
for s in steps:
    if not (SRC / s).exists():
        print("skip (not built yet):", s); continue
    print(f"== {s}", flush=True)
    r = subprocess.run([sys.executable, s], cwd=SRC, env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    if r.returncode:
        sys.exit(f"failed: {s}")
print("done -> viran-tender/out/report.md")
