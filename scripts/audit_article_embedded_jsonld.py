# -*- utf-8 -*-
"""Audit JSON-LD scripts embedded inside article bodies (they duplicate the theme's central schema)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle body } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

pat = re.compile(r"(?is)<script[^>]*application/ld\+json[^>]*>(.*?)</script>")
tot = 0
types = {}
hits = []
for r in rows:
    b = r["body"] or ""
    ms = pat.findall(b)
    if not ms:
        continue
    tot += 1
    ts = []
    for s in ms:
        for t in re.findall(r'"@type":\s*"([A-Za-z]+)"', s):
            types[t] = types.get(t, 0) + 1
            ts.append(t)
    hits.append({"handle": r["handle"], "n": len(ms), "types": ts})
print("articles with embedded JSON-LD:", tot, "of", len(rows))
print("types:", types)
json.dump(hits, open("dist/article_embedded_jsonld.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for h in hits[:12]:
    print("  ", h["handle"], h["n"], sorted(set(h["types"])))
