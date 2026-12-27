# -*- utf-8 -*-
"""How many articles lack a summary, and what does the live meta description look like without one?"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title summary publishedAt } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]
no = [a for a in rows if not (a.get("summary") or "").strip()]
print("articles", len(rows), "| no summary", len(no))
newest = sorted(no, key=lambda a: a["publishedAt"] or "", reverse=True)
for a in newest[:6]:
    print("   ", a["publishedAt"][:10], a["handle"])
io.open("dist/articles_no_summary.json", "w", encoding="utf-8").write(json.dumps(newest, ensure_ascii=False, indent=1))
