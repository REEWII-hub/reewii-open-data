# -*- utf-8 -*-
"""Internal link graph of articles: how many link to collections, products, data pages, calculators, other articles."""
import collections, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle body } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

c = collections.Counter()
per = []
for r in rows:
    b = r["body"] or ""
    hrefs = re.findall(r'href="(?:https://reewii\.com)?(/[^"#?]+)', b)
    n_coll = sum(1 for h in hrefs if h.startswith("/collections/"))
    n_prod = sum(1 for h in hrefs if h.startswith("/products/"))
    n_page = sum(1 for h in hrefs if h.startswith("/pages/"))
    n_blog = sum(1 for h in hrefs if h.startswith("/blogs/"))
    per.append({"handle": r["handle"], "coll": n_coll, "prod": n_prod, "page": n_page, "blog": n_blog})
    c["coll"] += n_coll; c["prod"] += n_prod; c["page"] += n_page; c["blog"] += n_blog
print("articles", len(rows))
print("total links: collections %d | products %d | pages %d | blog %d" % (c["coll"], c["prod"], c["page"], c["blog"]))
print("articles with 0 collection links:", sum(1 for p in per if p["coll"] == 0))
print("articles with 0 page links:", sum(1 for p in per if p["page"] == 0))
print("articles with >=1 collection link:", sum(1 for p in per if p["coll"] > 0))
json.dump(per, io.open("dist/article_link_graph.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
