# -*- utf-8 -*-
"""Flag collections whose meta description talks about a different category than its title."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { collections(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title seo { description } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["collections"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

STOP = {"the", "a", "an", "and", "or", "of", "for", "with", "in", "on", "to", "your", "reewii", "rewwii",
        "shop", "discover", "browse", "explore", "collection", "collections", "premium", "modern", "our",
        "every", "all", "set", "sets", "home", "furniture", "decor", "décor", "pieces", "piece"}


def toks(s):
    return {w for w in re.findall(r"[a-z]+", (s or "").lower()) if w not in STOP and len(w) > 2}


flag = []
for c in rows:
    d = ((c.get("seo") or {}).get("description") or "")
    t = toks(c["title"])
    if not t:
        continue
    head = d[:110]
    dh = toks(head)
    if not dh:
        continue
    overlap = t & dh
    ratio = len(overlap) / float(len(t))
    if ratio < 0.2:
        flag.append({"handle": c["handle"], "title": c["title"], "desc": d[:150], "overlap": sorted(overlap)})

print("flagged", len(flag), "of", len(rows))
io.open("dist/coll_desc_mismatch.json", "w", encoding="utf-8").write(json.dumps(flag, ensure_ascii=False, indent=1))
for f in flag[:18]:
    print("- %-30s %-34s | %s" % (f["handle"][:30], f["title"][:34], f["desc"][:90]))
