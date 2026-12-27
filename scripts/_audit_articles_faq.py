# -*- utf-8 -*-
"""List articles with no faq_json and show whether their body already carries a Q&A block."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($after: String) { articles(first: 250, after: $after) { pageInfo { hasNextPage endCursor }
  nodes { id handle title summary body publishedAt metafield(namespace: "custom", key: "faq_json") { value } } } }"""

rows, after, has = [], None, True
while has:
    d = gql(Q, {"after": after})["articles"]
    rows += d["nodes"]; has = d["pageInfo"]["hasNextPage"]; after = d["pageInfo"]["endCursor"]

miss = [r for r in rows if not (r.get("metafield") or {}).get("value")]
print("total", len(rows), "no faq", len(miss))
for r in miss:
    b = r["body"] or ""
    has_q = len(re.findall(r"<h[23][^>]*>[^<]*\?</h[23]>", b))
    has_faq_h = len(re.findall(r"(?i)frequently asked|FAQ", b))
    qmark = b.count("?")
    print("%-46s len=%6d q_head=%d faqword=%d q=%d  %s" % (r["handle"][:46], len(b), has_q, has_faq_h, qmark, r["publishedAt"][:10]))
json.dump([{"handle": r["handle"], "id": r["id"], "len": len(r["body"] or "")} for r in miss],
          open("dist/articles_no_faq.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
