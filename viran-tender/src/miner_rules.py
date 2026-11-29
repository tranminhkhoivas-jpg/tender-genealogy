"""Angle miner, stage C: turn quoted triggers into rule cards (auto-growing rulebook).

1. Keep triggers that happened at least 30 days before the tender (30 <= lead_days < 10 years), confidence >= 0.5.
2. One LLM call maps the free-text labels to a small set of canonical trigger types
   (the mapping is saved, so a human can audit every label -> type decision).
3. For each type: number of tenders, lead-time quartiles, where it is public, best example.
A type seen in >= MIN_N tenders becomes a rule card M1, M2, ... New document batches
can create new types: that is the "find angles again and again" loop.
Output: evidence/rule_cards.csv, evidence/label_map.json, evidence/miner_triggers_typed.csv
"""
import json, re
import pandas as pd, requests
from common import env, EVID, _cached

MODEL, MIN_N = "anthropic/claude-haiku-5.5", 3
src = EVID / "miner_triggers.csv"
if not src.exists():
    print("skip: no miner_triggers.csv yet (run miner_llm.py)"); raise SystemExit(0)
t = pd.read_csv(src)
t = t[(t.lead_days >= 30) & (t.lead_days < 3650) & (t.confidence.fillna(0) >= 0.5)].copy()
labels = sorted(t.label.dropna().astype(str).unique())

def llm(prompt, max_tokens):
    payload = {"model": MODEL, "messages": [{"role": "user", "content": prompt}], "max_tokens": max_tokens,
               "temperature": 0, "response_format": {"type": "json_object"}}

    def call():
        r = requests.post("https://openrouter.ai/api/v1/chat/completions",
                          headers={"Authorization": "Bearer " + env("OPENROUTER_API_KEY")}, json=payload, timeout=300)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    txt = _cached("llm", payload, call)
    return json.loads(txt[txt.find("{"): txt.rfind("}") + 1])


# Step 1: define at most 18 types from all labels. Step 2: map labels in chunks of 60 to
# exactly those type names (one big call skipped most labels: 29 of 243 mapped).
def build_map():
    res = llm("Here are trigger labels (events that preceded public tenders). Define at most 18 canonical, "
              "generic trigger types useful as early-warning rules for suppliers. Return JSON only: "
              '{"types":[{"type":"short name","where_public":"where an outsider sees it before the tender"}]}\nLabels:\n'
              + "\n".join(labels), 3000)
    names = [x["type"] for x in res["types"]]
    res["map"] = {}
    for i in range(0, len(labels), 60):
        chunk = labels[i:i + 60]
        m = llm("Map each label to exactly one of these types (copy the type name exactly, or \"other\"):\n"
                + "\n".join(names) + '\nReturn JSON only: {"map":{"<label>":"<type>"}} with every label below as a key.\nLabels:\n'
                + "\n".join(chunk), 4000).get("map", {})
        res["map"].update({k: v for k, v in m.items() if k in chunk and (v in names or v == "other")})
    return res


try:
    res = build_map()
except Exception as e:  # no LLM cache and no OPENROUTER_API_KEY (e.g. a judge's keyless --fast run): reuse the saved, audited map
    if not (EVID / "label_map.json").exists():
        raise
    print(f"miner_rules: LLM unavailable ({type(e).__name__}); using saved evidence/label_map.json")
    res = json.loads((EVID / "label_map.json").read_text(encoding="utf-8"))
(EVID / "label_map.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"labels={len(labels)} mapped={len(res['map'])}")
where = {x["type"]: x.get("where_public", "") for x in res["types"]}
t["type"] = t.label.map(res["map"]).fillna("other")

cards = []
for typ, g in t.groupby("type"):
    n = g.tender_id.nunique()
    if n < MIN_N or typ == "other":
        continue
    # example = most typical member: label sharing most word stems with the type name (LLM mapping is noisy), then confidence
    stem = lambda s: {w[:5] for w in re.findall(r"[a-z]{4,}", str(s).lower())}  # 5-letter stems: reorganised ~ reorganisation
    tw = stem(typ)
    g = g.assign(fit=g.label.apply(lambda l: len(tw & stem(l))))
    g = g.assign(exact=g.event_date.astype(str).str.len() >= 10)  # a full date is better proof than a year
    best = g.sort_values(["fit", "exact", "confidence", "lead_days"], ascending=False).iloc[0]
    cards.append({"label": typ, "family": g.family.mode().iloc[0], "n": n,
                  "median_lead": g.lead_days.median(), "p25": g.lead_days.quantile(.25), "p75": g.lead_days.quantile(.75),
                  "where_public": where.get(typ, ""),
                  "example": f'{best.event_date}: "{str(best.quote)[:180]}" -> tender {best.tender_date} '
                             f'[{str(best.tender_title)[:70]}]({best.tender_url}) ({int(best.lead_days)} days)'})
cards = pd.DataFrame(cards).sort_values("n", ascending=False).reset_index(drop=True)
cards.insert(0, "card_id", [f"M{i+1}" for i in range(len(cards))])
cards.to_csv(EVID / "rule_cards.csv", index=False, encoding="utf-8")
t.to_csv(EVID / "miner_triggers_typed.csv", index=False, encoding="utf-8")
print(cards[["card_id", "label", "n", "median_lead"]].to_string())
