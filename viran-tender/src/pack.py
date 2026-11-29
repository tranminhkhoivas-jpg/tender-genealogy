"""Build the judge zip: viran-tender/ without hf/ (judges download their own dataset) and with only the cache files the
keyless demo reads, so `python viran-tender/run.py --fast` gives the same numbers on a fresh machine with no API key.

The full cache is ~4.5 GB (TED and BZP answers of the full rebuild). This runs run.py --fast once with CACHE_LOG set,
keeps every cache file that run read plus all cache/llm-*.json (check_claims sums the LLM cost from them), and zips.
Run: python viran-tender/src/pack.py   -> viran-tender/viran-tender_judges.zip
"""
import os, subprocess, sys, zipfile
from common import ROOT

log = ROOT / "cache" / "_pack_access.txt"
log.unlink(missing_ok=True)
r = subprocess.run([sys.executable, str(ROOT / "run.py"), "--fast"], env={**os.environ, "CACHE_LOG": str(log)})
if r.returncode:
    sys.exit("run.py --fast failed; not packing")
# DEMO extra 2 (family tree of 366330-2026) must also run offline from the zip: record its cache reads too
r = subprocess.run([sys.executable, str(ROOT / "src" / "g1_genealogy.py"), "366330-2026"], env={**os.environ, "CACHE_LOG": str(log)}, capture_output=True)
if r.returncode:
    sys.exit("g1_genealogy.py 366330-2026 failed; not packing")
keep = set(log.read_text().split()) | {f.name for f in (ROOT / "cache").glob("llm-*.json")}
log.unlink()
out = ROOT / "viran-tender_judges.zip"  # inside our own folder; skipped below
skip_dirs = {"hf", "cache", "__pycache__", "polish"}  # polish/: vpolish working folder (Remotion project, 75 MB render); video is uploaded separately; design/*.png (vdesign screenshots, 12 MB) also skipped below
n = 0
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in ROOT.rglob("*"):
        rel = f.relative_to(ROOT)
        if f.is_dir() or rel.parts[0] in skip_dirs or (rel.parts[0] == "design" and f.suffix == ".png") or "__pycache__" in rel.parts or f.name in (".env", "NEEDS-FROM-USER.md", "viran-tender_judges.zip", "Viran-challenge-slides.pdf", "Viran-challenge-slides.txt"):
            continue
        z.write(f, "viran-tender/" + rel.as_posix()); n += 1
    for name in sorted(keep):
        if (ROOT / "cache" / name).exists():
            z.write(ROOT / "cache" / name, "viran-tender/cache/" + name); n += 1
print(f"{out.name}: {n} files, {out.stat().st_size / 1e6:.0f} MB ({len(keep)} cache files)")
