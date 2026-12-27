# -*- utf-8 -*-
"""Audit the article corpus: FAQ metafield coverage, seo fields, internal links to dataset pages."""
import hashlib, io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { handle title publishedAt summary body
          faq: metafield(namespace: "custom", key: "faq_json") { value } } } }"""
rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

n = len(rows)
faq = sum(1 for a in rows if ((a.get("faq") or {}).get("value") or "").strip())
print("articles", n, "| with faq_json", faq, "(%.0f%%)" % (100.0 * faq / n))
miss_s = sum(1 for a in rows if not (a.get("summary") or "").strip())
print("missing summary", miss_s)

link_data = sum(1 for a in rows if re.search(r'href="[^"]*/pages/(sofa-sizes|rug-sizes|mattress-sizes|dining-table-sizes|closet-aisle|open-data|cite-reewii)', a.get("body") or ""))
link_calc = sum(1 for a in rows if re.search(r"/pages/(sofa-size-calculator|doorway-fit-calculator|rug-size-calculator)", a.get("body") or ""))
print("articles linking a dataset page", link_data, "| linking a calculator", link_calc)

no_faq = [a for a in rows if not ((a.get("faq") or {}).get("value") or "").strip()]
newest_no_faq = sorted(no_faq, key=lambda a: a["publishedAt"] or "", reverse=True)[:12]
print("--- newest articles without FAQ")
for a in newest_no_faq:
    print("   ", a["publishedAt"][:10], a["handle"], "|", a["title"][:70])
io.open("dist/articles_no_faq.json", "w", encoding="utf-8").write(json.dumps(
    [{"handle": a["handle"], "title": a["title"], "publishedAt": a["publishedAt"]} for a in no_faq], ensure_ascii=False, indent=1))
