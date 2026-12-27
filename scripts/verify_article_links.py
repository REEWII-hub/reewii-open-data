# -*- utf-8 -*-
"""Verify article body edits did not wipe other article fields, and re-count link coverage."""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title body image { url } faq: metafield(namespace: "custom", key: "faq_json") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

linked = [a for a in rows if "rw-sizing-refs" in (a.get("body") or "")]
faq = sum(1 for a in rows if ((a.get("faq") or {}).get("value") or "").strip())
img = sum(1 for a in rows if (a.get("image") or {}).get("url"))
print("articles", len(rows))
print("with sizing block", len(linked), "| with faq_json", faq, "| with image", img)
calc = sum(1 for a in rows if re.search(r"/pages/(sofa-size-calculator|doorway-fit-calculator|rug-size-calculator)", a.get("body") or ""))
data = sum(1 for a in rows if re.search(r"/pages/(sofa-sizes|rug-sizes|mattress-sizes|dining-table-sizes|closet-aisle)", a.get("body") or ""))
print("linking a calculator", calc, "| linking a dataset page", data, "| linking /pages/open-data",
      sum(1 for a in rows if "/pages/open-data" in (a.get("body") or "")))
for a in linked[:3]:
    i = a["body"].find("rw-sizing-refs")
    print("-", a["handle"], "|", re.sub(r"<[^>]+>", " ", a["body"][i:i + 320])[:220])
