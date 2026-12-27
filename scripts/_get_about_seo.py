# -*- utf-8 -*-
"""查 about-us 页面的 SEO 元字段（global.title_tag / global.description_tag）。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) {
  pages(first: 5, query: $q) {
    nodes {
      id handle title
      metafields(first: 20) { nodes { namespace key value type } }
    }
  }
}
"""
d = gql(Q, {"q": "handle:about-us"})
n = d["pages"]["nodes"][0]
print("id", n["id"], "| title", n["title"])
for mf in n["metafields"]["nodes"]:
    print("  %s.%s = %s" % (mf["namespace"], mf["key"], (mf["value"] or "")[:160]))
json.dump(n, open("dist/about_us_metafields.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
