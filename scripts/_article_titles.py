# -*- utf-8 -*-
"""Search blog article titles for keywords to avoid cannibalisation."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title publishedAt } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
print("articles", len(rows))
kws = ["crib", "stool", "bathroom", "laundry", "bookshelf", "curtain", "wall art", "dresser", "nightstand", "toilet", "counter"]
for kw in kws:
    hits = [a["title"] for a in rows if kw in a["title"].lower()]
    print("%-10s %d | %s" % (kw, len(hits), "; ".join(hits[:4])))
newest = sorted(rows, key=lambda a: a["publishedAt"] or "", reverse=True)[:8]
print("--- newest")
for a in newest:
    print(a["publishedAt"], a["handle"], "|", a["title"][:80])
