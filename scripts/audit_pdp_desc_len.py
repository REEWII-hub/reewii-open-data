# -*- utf-8 -*-
"""Word-count distribution of product descriptions in a 400-product sample."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { products(first: 100, after: $after) { pageInfo { hasNextPage endCursor } nodes { handle title descriptionHtml } } }"""
rows, after, has = [], None, True
while has and len(rows) < 400:
    d = gql(Q, {"after": after})["products"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

def wc(h):
    t = re.sub(r"<[^>]+>", " ", h or "")
    t = re.sub(r"&[a-z]+;", " ", t)
    return len([w for w in re.split(r"\s+", t) if w])

counts = sorted(wc(p["descriptionHtml"]) for p in rows)
print("n", len(counts), "min", counts[0], "median", counts[len(counts)//2], "max", counts[-1])
for thr in (20, 40, 60, 80, 120, 200):
    print("  words < %3d : %3d (%.0f%%)" % (thr, sum(1 for c in counts if c < thr), 100.0 * sum(1 for c in counts if c < thr) / len(counts)))
short = [p for p in rows if wc(p["descriptionHtml"]) < 40][:5]
for p in short:
    print("  ".rjust(3), p["handle"], "|", re.sub(r"<[^>]+>", " ", p["descriptionHtml"])[:120])
