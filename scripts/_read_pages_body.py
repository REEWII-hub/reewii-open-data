# -*- coding: utf-8 -*-
"""只读：拉 lighting-placement 与 open-data 两个 page 的 body，检查 JSON-LD 现状。"""
import json
import re
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

Q = """
query($q: String!) {
  pages(first: 5, query: $q) {
    nodes { id handle title updatedAt }
  }
}
"""
for handle in ("lighting-placement", "open-data"):
    d = gql(Q, {"q": "handle:%s" % handle})
    print(handle, d["pages"]["nodes"])

Q2 = """
query($id: ID!) { page(id: $id) { id handle title body } }
"""
d = gql(Q2, {"id": "gid://shopify/Page/173418971430"})  # open-data
body = d["page"]["body"]
print("\nopen-data body len=%d  ldjson_blocks=%d" % (len(body), len(re.findall(r'application/ld\+json', body))))
cat = [m for m in re.finditer(r'application/ld\+json["\']?[^>]*>(.*?)</script>', body, re.S)]
for m in cat:
    txt = m.group(1)
    if "DataCatalog" in txt:
        print("catalog block chars:", len(txt))
        obj = json.loads(txt)
        items = obj.get("dataset", [])
        print("catalog keys:", list(obj))
        print("dataset entries:", len(items))
        print("last entry:", json.dumps(items[-1], ensure_ascii=False)[:400])
        print("has datePublished:", "datePublished" in obj, " dateModified:", "dateModified" in obj)
        break
