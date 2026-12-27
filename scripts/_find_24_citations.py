# -*- coding: utf-8 -*-
"""Find pages whose body still cites '24 ... datasets' while the release is 25."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($after: String) {
  pages(first: 250, after: $after) {
    nodes { id handle title templateSuffix body }
    pageInfo { hasNextPage endCursor }
  }
}"""

pages, cur = [], None
while True:
    d = gql(Q, {"after": cur})["pages"]
    pages += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

pats = [r"24 US furniture", r"24 datasets", r"24 sizing", r"\(24 tables", r"24 tables"]
found = []
for p in pages:
    body = p["body"] or ""
    hits = [(pat, len(re.findall(pat, body, re.I))) for pat in pats]
    hits = [h for h in hits if h[1]]
    if hits:
        found.append((p["handle"], p["id"].split("/")[-1], hits))
        print("%-40s %s %s" % (p["handle"], p["id"].split("/")[-1], hits))

print("pages scanned:", len(pages), "| pages citing 24:", len(found))
io.open(r"dist\pages_citing_24.json", "w", encoding="utf-8").write(
    json.dumps([{"handle": h, "id": i, "hits": hi} for h, i, hi in found], ensure_ascii=False, indent=1))
