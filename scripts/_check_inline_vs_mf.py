# -*- utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle metafield(namespace: "custom", key: "faq_json") { value } } } }"""
plan = json.load(open("dist/article_inline_faq_strip.json", encoding="utf-8"))
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
mf = {r["handle"]: r["metafield"]["value"] if r.get("metafield") else None for r in rows}
same = fewer = more = 0
bad = []
for p in plan:
    if not p["had_mf"]:
        continue
    try:
        cur = json.loads(mf[p["handle"]])
    except Exception:
        cur = []
    if len(cur) >= len(p["pairs"]):
        same += 1
    else:
        fewer += 1; bad.append((p["handle"], len(p["pairs"]), len(cur)))
print("metafield coverage >= inline pairs:", same, "| metafield has fewer:", fewer)
for b in bad[:10]:
    print("  ", b)
