# -*- coding: utf-8 -*-
"""修正三页旧口径：cite 24→25 datasets；open-data 镜像 24→25 table links；changelog 的 title_tag/desc 与 24-table set。"""
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa: E402

OPEN = "gid://shopify/Page/173418971430"
CITE = "gid://shopify/Page/173672923430"
CHG = "gid://shopify/Page/173673316646"

PAGE_MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
  page { handle } userErrors { field message } } }'''

EDITS = {
    CITE: [("ReeWii publishes 24 furniture dimension and clearance datasets, 287 rows",
            "ReeWii publishes 25 furniture dimension and clearance datasets, 287 rows")],
    OPEN: [("mirror of the Open Data directory with the same 24 table links",
            "mirror of the Open Data directory with the same 25 table links"),
           ("Directory mirror hosted on Google Sites with the same 24 table links",
            "Directory mirror hosted on Google Sites with the same 25 table links")],
    CHG: [("do not cite it for the 24-table set", "do not cite it for the 25-table set")],
}

for pid, pairs in EDITS.items():
    body = gql('query{ page(id:"%s"){ body } }' % pid)["page"]["body"]
    n0 = len(body.encode())
    ok = 0
    for old, new in pairs:
        c = body.count(old)
        body = body.replace(old, new)
        ok += c
        print("  %-58s x%d" % (old[:58], c))
    if not ok:
        print("  no change for", pid)
        continue
    r = gql(PAGE_MUT, {"id": pid, "page": {"body": body}})["pageUpdate"]
    print("page %s userErrors=%s bytes %d->%d" % (pid.split("/")[-1], r["userErrors"], n0, len(body.encode())))

# changelog title / description tags
MF = '''mutation s($mf: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $mf) {
  metafields { key } userErrors { field message } } }'''
mf = [
    {"ownerId": CHG, "namespace": "global", "key": "title_tag", "type": "single_line_text_field",
     "value": "ReeWii Open Data changelog: 25 datasets, 287 rows, every release"},
    {"ownerId": CHG, "namespace": "global", "key": "description_tag", "type": "single_line_text_field",
     "value": "Release history of the ReeWii furniture datasets: 4 to 25 tables, 54 to 287 rows, version DOIs, and which version to quote."},
]
r = gql(MF, {"mf": mf})["metafieldsSet"]
print("metafieldsSet userErrors:", r["userErrors"], "| keys:", [m["key"] for m in r["metafields"]])
