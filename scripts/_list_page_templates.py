# -*- utf-8 -*-
"""列出全站 pages 及其 templateSuffix，找出继承了默认 page.json 的页面。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query Pages($cursor: String) {
  pages(first: 50, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes { handle title templateSuffix isPublished }
  }
}
"""
rows = []
cursor = None
while True:
    d = gql(Q, {"cursor": cursor})
    p = d["pages"]
    rows += p["nodes"]
    if not p["pageInfo"]["hasNextPage"]:
        break
    cursor = p["pageInfo"]["endCursor"]

json.dump(rows, open("dist/pages_templates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
none = [r["handle"] for r in rows if not r["templateSuffix"]]
print("total pages", len(rows))
print("templateSuffix=None:", len(none))
for h in none:
    print("  -", h)
from collections import Counter
print("suffix distribution:", Counter([(r["templateSuffix"] or "<none>") for r in rows]).most_common())
