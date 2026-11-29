"""Hub cover image: out/cover.html (numbers read from evidence/), rendered to out/cover.png with headless Edge or Chrome.

Run: python src/cover.py
"""
import json, shutil, subprocess
from common import EVID, ROOT

J = lambda f: json.loads((EVID / f).read_text(encoding="utf-8"))
g, p1, cup = J("g1_coverage.json"), J("p1_plan_summary.json"), J("p3_cited_ids.json")["by_type"]["CUP"]
pct = lambda x: f"{round(100 * x)}%"
facts = [(pct(g["pin_only"]), "of 300 random TED calls had the official early warning (a prior information notice)"),
         (pct(p1["share_in_plan"]), f"of Polish national calls cite their line in the buyer's public plan, published a median {p1['median_lead_days']:.0f} days earlier"),
         (f"{cup['median_lead_days']:.0f} days", f"median time from registering an Italian CUP project code to the tender citing it ({pct(cup['share_with_documents'])} of Italian tenders with documents cite one)")]
if (EVID / "p4_cup_forward.json").exists():  # senior review 9: the tender that never drops
    f4 = J("p4_cup_forward.json"); facts[2] = (pct(f4["value_by_procedure"]["direct award"]["cig_share"]), f"of contracts after an Italian PNRR project code were direct awards: no tender to wait for. The code was on the public list a median {f4['purchase_median_days_from_public_list']:.0f} days before the contract")
lb = J("ledger_replay.json")["by_date"]["2026-09-01"]["B_windows"] if (EVID / "ledger_replay.json").exists() else None
if lb: facts.append((pct(lb["share"]), f"of contract-expiry forecasts the rules would have made on 1 Sep 2026 came true by 28 Nov (placebo {pct(lb['placebo_share'])})"))
rows = "".join(f'<div class="f"><b>{a}</b><span>{b}</span></div>' for a, b in facts)
# vdesign: same tokens as the site (design/DIRECTION.md): cool paper, ink, stamp blue and stamp red, Bodoni Moda + Public Sans + IBM Plex Mono
html = f"""<!doctype html><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..900;1,6..96,400..900&family=IBM+Plex+Mono:wght@500;600&family=Public+Sans:wght@400..700&display=swap"><style>
body{{margin:0;width:1600px;height:900px;background:#f2f3ee;color:#14161a;font-family:"Public Sans","Segoe UI",Arial,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 110px;box-sizing:border-box}}
.h{{display:grid;grid-template-columns:7fr 5fr;gap:64px;align-items:end;margin-bottom:44px}}
h1{{font:600 150px/.9 "Bodoni Moda","Bodoni MT",Didot,Georgia,serif;font-variation-settings:"opsz" 40;letter-spacing:-4px;margin:0}} h1 i{{font-weight:500}}
p.t{{font-size:29px;line-height:1.4;margin:0 0 14px}}
.f{{display:grid;grid-template-columns:250px 1fr;column-gap:40px;align-items:center;padding:13px 0 15px;border-top:1px solid #c5c8be}} .h+.f{{border-top:2px solid #14161a}}
.f b{{font:600 66px/1 "Bodoni Moda","Bodoni MT",Didot,Georgia,serif;font-variation-settings:"opsz" 11;font-variant-numeric:lining-nums;letter-spacing:-1.5px;white-space:nowrap}} .f b{{color:#1b3db0}} .h+.f b{{color:#14161a}}
.f span{{font-size:25px;max-width:1080px;line-height:1.3;color:#474c55}}
small{{margin-top:26px;font:600 17px "IBM Plex Mono",Consolas,monospace;letter-spacing:1.5px;text-transform:uppercase;color:#c0281a}}</style>
<div class="h"><h1>Tender <i>Genealogy</i></h1><p class="t">A tender often tells you where it came from. We learn which public events come before a purchase and watch for them before the next tender appears.</p></div>
{rows}<small>Viran challenge, PromptHack 05. Every number traced to a dated public source.</small>"""
out = ROOT / "out"; (out / "cover.html").write_text(html, encoding="utf-8")
exe = next((e for e in [shutil.which("msedge"), shutil.which("chrome"), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                        r"C:\Program Files\Google\Chrome\Application\chrome.exe"] if e and shutil.os.path.exists(e)), None)
if exe:
    subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", f"--screenshot={out / 'cover.png'}", "--window-size=1600,900",
                    (out / "cover.html").as_uri()], timeout=60, capture_output=True)
print("cover:", out / "cover.png" if (out / "cover.png").exists() else "html only (no Edge/Chrome found)")
