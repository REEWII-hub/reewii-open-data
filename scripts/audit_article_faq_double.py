# -*- utf-8 -*-
"""Audit: does an article carry an inline FAQ block in body while also having custom.faq_json (double rendering)?"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle body metafield(namespace: "custom", key: "faq_json") { value } } } }"""

rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

pat = re.compile(r"(?i)<h2[^>]*>[^<]*(frequently asked|questions people ask|faq)[^<]*</h2>")
both = inline_only = mf_only = neither = 0
stats = []
for r in rows:
    inl = len(pat.findall(r["body"] or ""))
    mf = bool((r.get("metafield") or {}).get("value"))
    if inl and mf: both += 1
    elif inl: inline_only += 1
    elif mf: mf_only += 1
    else: neither += 1
    stats.append({"handle": r["handle"], "inline": inl, "mf": mf})
print("total", len(rows))
print("inline+mf (double render)", both)
print("inline only (no schema)  ", inline_only)
print("metafield only           ", mf_only)
print("neither                  ", neither)
json.dump(stats, open("dist/article_faq_audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("inline+mf handles:", [s["handle"] for s in stats if s["inline"] and s["mf"]][:20])
