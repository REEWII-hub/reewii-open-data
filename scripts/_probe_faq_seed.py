# -*- utf-8 -*-
"""看 llms-txt 与 open-data-changelog 的模板归属、正文、已有 FAQ 元字段。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) {
  pages(first: 3, query: $q) {
    nodes { id handle title templateSuffix body
      metafields(first: 10) { nodes { namespace key value type } } }
  }
}
"""
for h in ["llms-txt", "open-data-changelog"]:
    n = gql(Q, {"q": "handle:%s" % h})["pages"]["nodes"][0]
    body = n["body"] or ""
    plain = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
    plain = re.sub(r"<[^>]+>", " ", plain)
    plain = re.sub(r"\s+", " ", plain).strip()
    print("==", h, n["id"], "| suffix:", n["templateSuffix"], "| body", len(body), "| 可读", len(plain))
    print("   正文前 300:", plain[:300])
    print("   元字段:", [(m["namespace"], m["key"], len(m["value"] or ""), m["type"]) for m in n["metafields"]["nodes"]])

# 模板 content 是否挂了 faq schema
TQ = """
query($names: [String!]!) { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(filenames: $names, first: 1) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }
"""
for name in ["templates/page.content.json", "templates/page.json"]:
    nodes = gql(TQ, {"names": [name]})["theme"]["files"]["nodes"]
    if not nodes:
        print(name, "不存在"); continue
    c = nodes[0]["body"]["content"]
    print(name, "| faq-schema-only 引用:", "rw-faq-schema-only" in c, "| rw-style-faq:", "rw-style-faq" in c, "| 长度", len(c))
