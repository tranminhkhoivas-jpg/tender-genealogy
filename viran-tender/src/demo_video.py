"""90-second captioned demo video (senior review 10 step 2): out/demo.mp4, no sound.

One frame per panel of out/demo.html (run src/demo_page.py first): the page is shown with only that panel visible and a
caption bar, screenshotted with headless Edge/Chrome (browser lookup from cover.py), then joined by ffmpeg as a slideshow.
Captions carry no numbers (the numbers are on the panel, read from evidence/), so nothing here can drift from the data.
Run: python src/demo_video.py
"""
import os, pathlib, subprocess, shutil
from common import ROOT
from cover import exe  # ponytail: importing cover also rebuilds cover.png (deterministic, byte-identical)


def shot(cmd, **k):  # ponytail: headless Edge sometimes writes the png, then hangs on exit (seen 12:04, 12:28); accept the png if it is there
    png = next(a.split("=", 1)[1] for a in cmd if a.startswith("--screenshot="))
    pathlib.Path(png).unlink(missing_ok=True)  # so a stale png from an earlier run cannot pass the check
    try:
        subprocess.run(cmd, **k)
    except subprocess.TimeoutExpired:
        assert pathlib.Path(png).exists(), f"Edge timed out and wrote no {png}"

OUT = ROOT / "out"; TMP = OUT / "video_frames"; TMP.mkdir(exist_ok=True)
page = (OUT / "demo.html").read_text(encoding="utf-8")
CAPS = [  # (seconds, caption); index 0 = title frame (header only)
    (8, "Tender Genealogy: a public tender often tells you where it came from. We read those origins and watch for them before the next tender appears."),
    (18, "Poland: the tender cites a line of the buyer's public procurement plan, published months before. Lubawa planned its generator in January; the tender came in August."),
    (18, "Italy: almost no project becomes an open tender (0.9%). The project code on OpenCUP is the only public warning, months before the direct award."),
    (16, "Found by itself: a miner ranks the ID formats tenders print. It found the Polish and Italian registries again, and new ones, checked in their own open data."),
    (16, "Did it work last time? The same rules run on 1 Sep 2026, scored on 28 Nov 2026, against a placebo. Every forecast is listed with its links."),
    (14, "Check us: the forecasts of 28 Nov 2026 are sealed with a hash in the hub submission. One command scores them on any later day."),
]
lst = []
for i, (sec, cap) in enumerate(CAPS):
    hide = "section,footer{display:none}" + (f"section:nth-of-type({i}){{display:block;min-height:0;padding-top:30px}}header{{display:none}}" if i else "")  # vdesign page: header is the hero, nav.top stays
    f = TMP / f"f{i}.html"
    f.write_text(page.replace("</style>", hide + """#cap{position:fixed;left:0;right:0;bottom:0;background:#0f1d2bee;color:#f3efe6;
font:26px/1.4 Arial,sans-serif;padding:22px 8vw}</style>""") + f'<div id="cap">{cap}</div>', encoding="utf-8")
    png = TMP / f"f{i}.png"
    shot([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--virtual-time-budget=6000", f"--screenshot={png}", "--window-size=1600,900", f.as_uri()],
                   timeout=60, capture_output=True)
    lst.append(f"file '{png.name}'\nduration {sec}")
(TMP / "list.txt").write_text("\n".join(lst) + f"\nfile 'f{len(CAPS) - 1}.png'\n", encoding="utf-8")  # concat demuxer needs the last file twice
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", "list.txt", "-vf", "fps=10,format=yuv420p", "-c:v", "libx264", "-t", str(sum(s for s, _ in CAPS)),
                str(OUT / "demo.mp4")], cwd=TMP, check=True)
os.environ.get("KEEP_FRAMES") or shutil.rmtree(TMP)  # ponytail: frames are rebuilt in seconds; keep only the mp4
print("demo video ->", OUT / "demo.mp4", f"({sum(s for s, _ in CAPS)} s)")
