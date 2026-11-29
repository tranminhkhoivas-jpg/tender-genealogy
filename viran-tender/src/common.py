"""Shared helpers: paths, .env loading, duckdb view, cached TED search."""
import hashlib, json, os, re, time
from pathlib import Path
import duckdb, requests

ROOT = Path(__file__).resolve().parents[1]          # viran-tender/
PROJECT = ROOT.parent
NOTICES = (ROOT / "hf/data/notices.parquet").as_posix()
DOCS = (ROOT / "hf/data/documents.parquet").as_posix()
EVID = ROOT / "evidence"; EVID.mkdir(exist_ok=True)
CACHE = ROOT / "cache"; CACHE.mkdir(exist_ok=True)


def env(name):
    """Read a key from the project root .env (never print it)."""
    if os.environ.get(name):
        return os.environ[name]
    p = PROJECT / ".env"  # optional: judges without a key run on the cached LLM answers in cache/
    for line in (open(p, encoding="utf-8-sig") if p.exists() else []):
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def db():
    con = duckdb.connect()
    con.sql(f"create view n as select * from '{NOTICES}'")
    con.sql(f"create view d as select * from '{DOCS}'")
    return con


def _cached(kind, payload, fn):
    key = hashlib.sha1(json.dumps(payload, sort_keys=True).encode()).hexdigest()
    f = CACHE / f"{kind}-{key}.json"
    if os.environ.get("CACHE_LOG"):  # pack.py: record which cache files a run reads
        open(os.environ["CACHE_LOG"], "a").write(f.name + "\n")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    out = fn()
    f.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
    return out


def ted_search(query, fields, limit=50):
    """TED v3 expert search, cached on disk. No key needed."""
    body = {"query": query, "fields": fields, "limit": limit}
    def call():
        for i in range(4):
            r = requests.post("https://api.ted.europa.eu/v3/notices/search", json=body, timeout=60)
            if r.status_code == 429:
                time.sleep(5 * (i + 1)); continue
            if r.status_code != 200:
                return {"error": r.status_code, "text": r.text[:300], "notices": []}
            return r.json()
        return {"error": 429, "notices": []}
    return _cached("ted", body, call)


def ted_url(pubno):
    return f"https://ted.europa.eu/en/notice/-/detail/{pubno}"


def words(s):
    return {w for w in re.findall(r"[^\W\d_]{4,}", (s or "").lower())}


BZP = "https://ezamowienia.gov.pl/mo-board/api/v1"


def bzp_day(day, notice_type="ContractNotice"):
    """All BZP notices of one day. The API returns at most 500 per call, ascending from PublicationDateFrom, and ignores the
    time in PublicationDateTo, so page with a cursor: next From = last publicationDate seen. Cached per cursor."""
    import requests, time
    out, cur = {}, f"{day}T00:00:00"
    while True:
        def call(cur=cur):
            for i in range(4):
                r = requests.get(f"{BZP}/notice", params={"NoticeType": notice_type, "PublicationDateFrom": cur,
                                                          "PublicationDateTo": day, "PageSize": 500}, timeout=120)
                if r.status_code == 200:
                    return r.json()
                time.sleep(3 * (i + 1))
            return []
        res = _cached("bzp", {"path": "notice-cursor", "type": notice_type, "from": cur, "day": day}, call)
        new = [x for x in res if x["noticeNumber"] not in out]
        out.update({x["noticeNumber"]: x for x in res})
        last = max((x["publicationDate"] for x in res), default="")
        if len(res) < 500 or not new or last[:10] > day:
            break
        cur = last[:19]
    return [x for x in out.values() if x["publicationDate"][:10] == day]


def buyer_q(name, award):
    """TED query part for "same buyer": same name OR same buyer identifier as the award notice (award = publication number
    or a TED URL holding it). Units get renamed (Region Stockholm - Serviceförvaltningen became Fastighets- och
    servicenämnden/Inköpscentralen in 2026 and its 28 Oct notice was missed by name). The identifier is written with or
    without separators ("2321000016" vs "232100-0016"), so both forms are asked."""
    import re
    q = f'buyer-name = "{str(name).replace(chr(34), "")}"'
    m = re.search(r"(\d+-\d{4})", str(award))
    ids = (ted_search(f"publication-number = {m.group(1)}", ["publication-number", "buyer-identifier"], limit=1).get("notices") or [{}])[0].get("buyer-identifier") if m else None
    if ids:
        i = ids[0]; d = re.sub(r"\W", "", i)
        v = {i, d} | ({f"{d[:6]}-{d[6:]}"} if len(d) == 10 and d.isdigit() else set())  # ponytail: Nordic 6-4 form only; other national formats need their own variant
        q += " OR buyer-identifier IN (" + " ".join(f'"{s}"' for s in sorted(v)) + ")"
    return q
