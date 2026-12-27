# -*- coding: utf-8 -*-
"""changelog 页第二轮：title/description tag 与两条 FAQ 的历史口径。

巡检第二轮剩下的 3 条：
  - <title> 里写着 "25 datasets, 287 rows, every release"（正文改不到 title）
  - FAQ "Release 1.0.0 opened with..." 没有历史语境词，被判成捆绑版本
  - FAQ "Release 2.3.0 added..." 同上
"""
import io, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql  # noqa

CHANGELOG = "gid://shopify/Page/173673316646"
APPLY = "--apply" in sys.argv
VER, NT, NR, DATE = "2.5.0", 28, 331, "2026-12-27"

Q = """query($id: ID!){ page(id: $id){ metafields(first: 20){ nodes { key value } } } }"""
nodes = gql(Q, {"id": CHANGELOG})["page"]["metafields"]["nodes"]
mf = {m["key"]: m["value"] for m in nodes}
for k in ("title_tag", "description_tag"):
    print(k, ":", mf.get(k))

tt = mf["title_tag"].replace("25 datasets, 287 rows", "%d datasets, %d rows" % (NT, NR))
td = mf["description_tag"].replace("25 datasets, 287 rows", "%d datasets, %d rows" % (NT, NR))
td = td.replace("Version DOI 10.5281/zenodo.25448057", "Version DOI 10.5281/zenodo.25672388")
td = td.replace("4 to 25 tables, 54 to 287 rows", "4 to %d tables, 54 to %d rows" % (NT, NR))
td = td.replace("2.4.0", VER)
print("title ->", tt)
print("desc  ->", td)

faq = json.loads(mf["faq_json"])
for item in faq:
    if item["q"].startswith("How many releases"):
        item["a"] = ("Ten releases between 2026-12-15 and %s. The first published release, 1.0.0, opened "
                     "with four datasets and 54 rows: furniture clearances, mattress sizes, sofa room fit "
                     "and dining table room fit." % DATE)
        print("faq ->", item["a"])
    if item["q"].startswith("Do documentation-only"):
        old = item["a"]
        item["a"] = ("No. Release 2.3.0 was documentation only: it added the static table explorer and a "
                     "field dictionary without touching a row, so no dataset version moved.")
        print("faq (old) ->", old)
        print("faq (new) ->", item["a"])

if not APPLY:
    print("[dry-run]")
    sys.exit(0)

MS = """mutation($mf: [MetafieldsSetInput!]!){ metafieldsSet(metafields: $mf){
  metafields { key } userErrors { field message code } } }"""
ops = [
    {"ownerId": CHANGELOG, "namespace": "global", "key": "title_tag",
     "type": "single_line_text_field", "value": tt},
    {"ownerId": CHANGELOG, "namespace": "global", "key": "description_tag",
     "type": "single_line_text_field", "value": td},
    {"ownerId": CHANGELOG, "namespace": "custom", "key": "faq_json", "type": "json",
     "value": json.dumps(faq, ensure_ascii=False, separators=(",", ":"))},
]
print("set:", gql(MS, {"mf": ops}))
