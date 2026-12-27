# -*- utf-8 -*-
import hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title metafield(namespace: "custom", key: "faq_json") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

sig = {}
tot = 0
for c in rows:
    v = (c.get("metafield") or {}).get("value")
    if not v:
        continue
    tot += 1
    try:
        faqs = json.loads(v)
    except Exception:
        continue
    h = hashlib.md5("|".join((f.get("a") or "") for f in faqs).encode()).hexdigest()[:6]
    sig.setdefault(h, []).append(c["handle"])
print("collections:", len(rows), "with FAQ:", tot, "distinct answer sets:", len(sig))
for h, hs in sorted(sig.items(), key=lambda kv: -len(kv[1]))[:12]:
    print("%s x%2d  %s" % (h, len(hs), ", ".join(hs[:6])))
