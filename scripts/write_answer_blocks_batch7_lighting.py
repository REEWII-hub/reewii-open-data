# -*- coding: utf-8 -*-
"""Batch 7：照明类集合的答案块（数据源改为新发布的 /pages/lighting-placement，12 行公开指引）。"""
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
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


NOTE = ("Inches unless stated, cm in brackets. Source: ReeWii lighting placement guide, 12 rows compiled from "
        "published installation guidance (Lowe's, Quoizel, Philips Hue, This Old House, Foundry Lighting, "
        "Portfolio Lighting, eHow), table page /pages/lighting-placement; verified 2026-12-20.")

BLOCKS = {
 "lighting": (
  "Pendants over an island hang 30 to 36 in above the countertop, which puts them 66 to 72 in above the "
  "floor on a 36 in counter. Space them 26 to 30 in apart, keep 12 in from each island end, and add 3 in "
  "of drop per foot of ceiling above 8 ft."),
 "shop-lighting": (
  "A wall sconce centres at 60 to 66 in above the floor, measured to the fixture centre. Beside a bed it "
  "drops to 48 to 60 in; flanking a bathroom mirror it sits at 64 to 70 in and 28 to 36 in apart, and a "
  "single fixture above that mirror rises to 75 to 80 in."),
 "wall-lights": (
  "Hallway sconces centre at 60 to 66 in above the floor and repeat every 6 to 8 ft. At an entryway the "
  "same fixture goes to 66 to 72 in, set 6 to 12 in out from the door casing, so the light lands on a "
  "face rather than a shoulder."),
 "spotlights": (
  "Recessed downlights space at half the ceiling height: 48 in at 8 ft, 54 in at 9 ft, 60 in at 10 ft. "
  "Wall-washing spots sit 18 to 24 in out from the wall and 36 to 48 in apart, task spots over cabinets "
  "12 to 18 in out from the cabinet face."),
 "picture-display-lighting": (
  "An adjustable spot lights wall art when it sits back 0.58 times the drop from ceiling to the art "
  "centre, aimed down at 30 degrees: a 4.5 ft drop puts the light 2.6 ft off the wall. Closer in and "
  "glare off the glass hides the work."),
}

bad = [(h, len(t.split())) for h, t in BLOCKS.items() if not (40 <= len(t.split()) <= 60)]
for h, t in BLOCKS.items():
    print("  %-30s %d words" % (h, len(t.split())))
if bad:
    print("OUT OF RANGE, abort:", bad)
    raise SystemExit

q = '{ collections(first: 20, query: %s) { nodes { id handle } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in BLOCKS))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("missing:", [h for h in BLOCKS if h not in ids])

mf = []
for h, t in BLOCKS.items():
    if h not in ids:
        continue
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": NOTE})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
