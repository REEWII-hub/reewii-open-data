# -*- utf-8 -*-
"""修 4 个长标题、seasonal 缺描述、lighting-placement 缺 H1。"""
import io, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PG = """{ pages(first:3, query: "%s") { nodes { id handle title body } } }"""
SET = """mutation($mfs:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$mfs){ metafields{ key } userErrors{ field message } } }"""
UPD = """mutation($id:ID!, $page:PageUpdateInput!){
  pageUpdate(id:$id, page:$page){ page{ id handle } userErrors{ field message } } }"""

TITLES = {
    "bedroom-furniture-guide": "Bedroom Furniture Guide: Bed Sizes & Layout | ReeWii",
    "shop-by-style": "Shop Furniture by Style: Modern, Farmhouse & More | ReeWii",
    "room-tour-mayas-sunlit-oakland-living-room": "Room Tour: Maya's Sunlit Oakland Living Room | ReeWii",
    "room-tour-sam-alex-small-space-sectional": "Room Tour: Sam & Alex's Small-Space Sectional | ReeWii",
}
DESCS = {
    "seasonal": "Seasonal furniture and decor for winter, spring, summer and fall: what to swap, what to store, and how to keep a room feeling fresh all year.",
}

mfs = []
for h, t in TITLES.items():
    n = gql(PG % ("handle:" + h))["pages"]["nodes"][0]
    print("%-45s old=%d" % (h, len(t)))
    mfs.append({"ownerId": n["id"], "namespace": "global", "key": "title_tag",
                "type": "single_line_text_field", "value": t})
for h, d in DESCS.items():
    n = gql(PG % ("handle:" + h))["pages"]["nodes"][0]
    mfs.append({"ownerId": n["id"], "namespace": "global", "key": "description_tag",
                "type": "single_line_text_field", "value": d})

r = gql(SET, {"mfs": mfs})["metafieldsSet"]
print("metafields userErrors:", r["userErrors"], "| 写入", len(r["metafields"]))

# lighting-placement 补 H1（正文当前没有 h1）
n = gql(PG % "handle:lighting-placement")["pages"]["nodes"][0]
body = n["body"] or ""
if "<h1" in body.lower():
    print("body 已有 h1，跳过")
else:
    new_body = "<h1>Lighting Placement Heights: Pendants, Sconces and Recessed</h1>\n" + body
    r2 = gql(UPD, {"id": n["id"], "page": {"body": new_body}})["pageUpdate"]
    print("lighting body h1 +len", len(new_body) - len(body), "| userErrors:", r2["userErrors"])
