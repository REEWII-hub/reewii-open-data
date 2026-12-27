# -*- utf-8 -*-
"""审计全站 pages 的 SEO 描述/标题（global.description_tag / global.title_tag），标出与现行配送退货口径冲突的。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($cursor: String) {
  pages(first: 50, after: $cursor) {
    pageInfo { hasNextPage endCursor }
    nodes {
      id handle title
      metafields(first: 3, keys: ["global.description_tag", "global.title_tag"]) {
        nodes { key value }
      }
    }
  }
}
"""
BAD = re.compile(r"(over\s*\$|minimum\s*\$|\$\s*\d|\d+[-\s]day|14\s*day)", re.I)
rows, cursor = [], None
while True:
    d = gql(Q, {"cursor": cursor})["pages"]
    for n in d["nodes"]:
        mf = {}
        for m in n["metafields"]["nodes"]:
            k = m["key"].split(".")[-1]
            mf[k] = m["value"]
        rows.append({"id": n["id"], "handle": n["handle"], "title": n["title"],
                     "title_tag": mf.get("title_tag"), "description_tag": mf.get("description_tag")})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]

json.dump(rows, open("dist/pages_seo_tags.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
have = [r for r in rows if r["description_tag"]]
bad = [r for r in have if BAD.search(r["description_tag"])]
print("pages", len(rows), "| 有 description_tag", len(have), "| 冲突", len(bad))
for r in bad:
    print(" -", r["handle"], "=>", r["description_tag"])
print("-- 无 description_tag 的页面数:", len(rows) - len(have))
