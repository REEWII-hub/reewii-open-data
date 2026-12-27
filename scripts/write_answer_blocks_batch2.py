# -*- coding: utf-8 -*-
"""Batch 2 of collection answer blocks: 6 more, all numbers read off published tables."""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r["data"]


def note(table, rows, page, date):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified %s." % (table, rows, page, date))


BLOCKS = {
 "tables": (
  "Under an 84 in three-seat sofa, a coffee table runs 42 to 56 in long and 24 in deep, set 18 in from "
  "the sofa. Leave 30 in of walkway past the table. Shorter sofas want a 29 to 39 in table; a 120 in "
  "sectional takes 60 to 80 in.",
  note("coffee-table-room.csv", 10, "/pages/coffee-table-sizes", "2026-12-15")),
 "chairs": (
  "Seat height follows the surface: 26 in for a 36 in kitchen counter, 30 in for a 42 in bar, with 10 to "
  "12 in between seat and top. At a dining table, allow 30 in of pull-out behind each chair to get in "
  "and out.",
  note("bar-stool-height.csv", 13, "/pages/bar-stool-height", "2026-12-16")),
 "bath": (
  "A 36 in vanity leaves 44 in of floor in front of it in a 5 by 8 ft bath, while a 4 by 6 ft powder room "
  "drops to 27 in. A 60 in double vanity with a 24 in swing door needs 74 in of clear floor.",
  note("bathroom-vanity-clearance.csv", 10, "/pages/bathroom-vanity-clearance", "2026-12-16")),
 "bedroom": (
  "A queen bed wants 36 in aisles at the side and foot, which works out to 132 in by 116 in of bedroom. "
  "Where 24 in secondary aisles are acceptable, the same queen fits in 108 in by 104 in.",
  note("bedroom-circulation.csv", 15, "/pages/bedroom-circulation", "2026-12-16")),
 "sectional-sofas": (
  "An L-shaped sectional runs about 120 in along the long side and 90 in where the return comes out, so "
  "plan a room at least 132 in across plus 36 in of walkway in front of the seats.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes", "2026-12-15")),
 "sofas-by-size": (
  "Sofa widths run from 58 in for a loveseat to 120 in for a five-seat or L-shaped model, with 84 in the "
  "common US three-seat. Choose the width from the wall first, then keep 6 in clear at each end and 36 in "
  "in front.",
  note("sofa-seat-room.csv", 10, "/pages/sofa-sizes", "2026-12-15")),
}

q = '{ collections(first: 10, query: %s) { nodes { id handle } } }' % json.dumps(" OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("resolved:", sorted(ids))

mf = []
for handle, (block, nt) in BLOCKS.items():
    if handle not in ids:
        print("MISSING", handle)
        continue
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_block", "type": "multi_line_text_field", "value": block})
    mf.append({"ownerId": ids[handle], "namespace": "custom", "key": "answer_note", "type": "multi_line_text_field", "value": nt})

r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "| written:", len(r["metafieldsSet"]["metafields"]))
for h, (blk, _) in BLOCKS.items():
    print("  %-16s %2d words" % (h, len(blk.split())))
