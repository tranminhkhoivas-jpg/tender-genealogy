"""Demo backup screenshots (EVENT.md: bring backup screenshots): out/backup/*.png of demo.html (whole page), report.md, supplier_33_all.md and the
terminal output of `run.py --fast`, rendered as plain text with headless Edge or Chrome (same browser lookup as cover.py).

Run: python src/backup_shots.py   (runs run.py --fast once for the terminal shot)
"""
import html, pathlib, subprocess, sys
from common import ROOT
from cover import exe  # ponytail: importing cover also rebuilds cover.png (deterministic, byte-identical)


def shot(cmd, **k):  # ponytail: headless Edge sometimes writes the png, then hangs on exit (seen 12:04, 12:28); accept the png if it is there
    png = next(a.split("=", 1)[1] for a in cmd if a.startswith("--screenshot="))
    pathlib.Path(png).unlink(missing_ok=True)  # so a stale png from an earlier run cannot pass the check
    try:
        subprocess.run(cmd, **k)
    except subprocess.TimeoutExpired:
        assert pathlib.Path(png).exists(), f"Edge timed out and wrote no {png}"

out = ROOT / "out" / "backup"; out.mkdir(exist_ok=True)
run = subprocess.run([sys.executable, str(ROOT / "run.py"), "--fast"], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT.parent)
pages = {"report": (ROOT / "out" / "report.md").read_text(encoding="utf-8"),
         "supplier_33_all": (ROOT / "out" / "supplier_33_all.md").read_text(encoding="utf-8"),
         "terminal": f"> python viran-tender/run.py --fast   (exit code {run.returncode})\n\n" + "\n".join((run.stdout + run.stderr).splitlines()[-60:])}
for name, text in pages.items():
    dark = name == "terminal"
    f = out / f"{name}.html"
    f.write_text(f"""<!doctype html><meta charset="utf-8"><style>body{{margin:0;padding:30px 40px;background:{'#111' if dark else '#fff'};
color:{'#ddd' if dark else '#222'}}} pre{{white-space:pre-wrap;font:17px/1.45 Consolas,monospace}}</style><pre>{html.escape(text)}</pre>""", encoding="utf-8")
    if exe:  # ponytail: first 2400 px only; the full file is in out/ if the judges want more
        shot([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", f"--screenshot={out / (name + '.png')}", "--window-size=1600,2400",
                        f.as_uri()], timeout=60, capture_output=True)
    print(name, "->", out / f"{name}.png" if (out / f"{name}.png").exists() else "html only")
# demo page (senior review 10 step 4): whole page in one PNG; panels lose their 88vh height so all five fit
demo = out / "demo.html"
demo.write_text((ROOT / "out" / "demo.html").read_text(encoding="utf-8").replace("</style>", "section{min-height:0}</style>"), encoding="utf-8")
if exe:
    shot([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", f"--screenshot={out / 'demo.png'}", "--window-size=1600,3950", demo.as_uri()],
                   timeout=60, capture_output=True)
print("demo ->", out / "demo.png" if (out / "demo.png").exists() else "html only")
