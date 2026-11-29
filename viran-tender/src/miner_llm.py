"""Angle miner, stage B: LLM turns stage-A snippets into dated, typed triggers.

For each tender: its title, buyer, publication date and up to 5 passages from its own
documents go to a small model (OpenRouter). The model must return only triggers it
can QUOTE verbatim, with the trigger's own date. Every output row keeps the quote, so
a human can check it against the document (no black box).
Then: lead_days = tender publication date - trigger date.
Output: evidence/miner_triggers.csv. Usage: python miner_llm.py [max_tenders]
"""
import json, os, sys, concurrent.futures as cf
import pandas as pd, requests
from common import db, env, EVID, _cached

MODEL = "anthropic/claude-haiku-5.5"
KEYS = ["family", "label", "event_date", "quote", "where_public", "before_tender", "confidence"]  # drop stray keys
KEY = env("OPENROUTER_API_KEY")
PROMPT = """You read passages from the documents of ONE public tender. Find events that happened BEFORE this tender was published and that caused or announced this purchase (a trigger): e.g. a council/board decision, a budget or investment plan, a project plan or needs study, an EU or state grant, a new building/renovation/permit, the current contract ending, a new law or strategy, an incident, a merger/reorganisation, a pilot.
Tender: "{title}" by {buyer}, published {pub}.
Passages:
{passages}

Return JSON only: {{"triggers":[{{"family":"decision|council|plan_budget|funding|prior_contract|building|law_strategy|other","label":"short English label of the trigger type (generic, e.g. 'municipal board approved project plan')","event_date":"YYYY-MM-DD or YYYY-MM or YYYY","quote":"verbatim words from the passage that show the event and its date, max 200 chars","where_public":"where an outsider could have seen this before the tender (e.g. council minutes, EU funding database, building permit register, previous award notice, budget document)","before_tender":true,"confidence":0.0}}]}}
Rules: only events with a date you can quote; skip laws, standards and regulations merely cited for compliance (include a law only if it directly forces THIS purchase); skip the decision that only launches this tender's procedure; skip the tender's own deadlines and contract periods of THIS tender unless it is the CURRENT/previous contract ending; empty list if none."""


def ask(t):
    passages = "\n".join(f"[{i+1}] ({r.family}) {r.snippet}" for i, r in enumerate(t["snips"].itertuples()))
    msg = PROMPT.format(title=t["title"], buyer=t["buyer"], pub=t["pub"], passages=passages)
    payload = {"model": MODEL, "messages": [{"role": "user", "content": msg}], "max_tokens": 900,
               "temperature": 0, "response_format": {"type": "json_object"}}
    def call():
        r = requests.post("https://openrouter.ai/api/v1/chat/completions",
                          headers={"Authorization": "Bearer " + KEY}, json=payload, timeout=120)
        r.raise_for_status()
        j = r.json()
        return {"content": j["choices"][0]["message"]["content"], "usage": j.get("usage", {})}
    try:
        out = _cached("llm", payload, call)
        txt = out["content"].strip().strip("`")
        txt = txt[txt.find("{"): txt.rfind("}") + 1]
        trig = json.loads(txt).get("triggers") or []
        return t, [x for x in trig if isinstance(x, dict)], out.get("usage", {})
    except Exception as e:
        return t, [], {"error": str(e)[:200]}


def main(limit=None):
    con = db()
    snips = pd.read_parquet(EVID / os.environ.get("SNIPPETS", "miner_snippets.parquet"))
    meta = con.sql("""select tender_id, any_value(title order by published_at) title,
                      any_value(buyer_name) buyer, any_value(country) country,
                      min(published_at) filter (where notice_type='competition') pub,
                      any_value(url order by published_at) url
                      from n group by 1""").df().set_index("tender_id")
    tasks = []
    for tid, g in snips.groupby("tender_id"):
        if tid not in meta.index or pd.isna(meta.loc[tid, "pub"]):
            continue
        m = meta.loc[tid]
        tasks.append({"tid": tid, "title": m.title, "buyer": m.buyer, "country": m.country,
                      "pub": m.pub.date().isoformat(), "url": m.url, "snips": g})
    tasks = tasks[:limit] if limit else tasks
    rows, cost_in, cost_out, errors = [], 0, 0, 0
    with cf.ThreadPoolExecutor(12) as ex:
        for t, trig, use in ex.map(ask, tasks):
            errors += "error" in use
            cost_in += use.get("prompt_tokens", 0); cost_out += use.get("completion_tokens", 0)
            for x in trig:
                rows.append({"tender_id": t["tid"], "country": t["country"], "buyer": t["buyer"],
                             "tender_title": t["title"], "tender_date": t["pub"], "tender_url": t["url"],
                             **{k: x.get(k) for k in KEYS}})
    df = pd.DataFrame(rows)
    if len(df):
        d = pd.to_datetime(df.event_date.astype(str).str.slice(0, 10), errors="coerce", format="mixed")
        df["lead_days"] = (pd.to_datetime(df.tender_date) - d).dt.days
    df.to_csv(EVID / os.environ.get("TRIGGERS", "miner_triggers.csv"), index=False, encoding="utf-8")
    print(f"tenders={len(tasks)} triggers={len(df)} errors={errors} tokens_in={cost_in} tokens_out={cost_out}")
    if len(df):
        ok = df[(df.lead_days > 0) & (df.lead_days < 3650)]
        print(ok.groupby("family").lead_days.agg(["count", "median"]).to_string())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
