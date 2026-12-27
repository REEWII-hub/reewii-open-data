# -*- coding: utf-8 -*-
"""答案块第十九批（batch 23）：高流量但无表品类，写定性块（正文不含任何数字）。
note 明确标注：该类目在 25 张表中无对应行，属编辑口径定性回答。
用法: python scripts\\write_answer_blocks_batch23.py [inspect|apply]
"""
import io, json, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "inspect").lower()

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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


NOTE = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
        "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-20.")

BLOCKS = [
 ("christmas-decor",
  "Christmas decor is a layering problem before it is a shopping problem: pick the tree silhouette and the light "
  "colour first, then let garlands, stockings and table pieces repeat that one finish so the room reads as a "
  "single scheme rather than a pile of ornaments."),

 ("gifts-shop",
  "Gift picks work best when the category does the choosing: home, kitchen and comfort pieces suit people you know "
  "well, while candles, textiles and small decor cover the ones you do not, because taste in a gift reads faster "
  "than size or price."),

 ("party-supplies",
  "Party supplies are bought as a set, not as items: settle the table cover and the plates first, then match "
  "napkins, cups and cutlery to that base, and keep the serving pieces neutral so the same plates work for the next "
  "occasion."),

 ("party-and-celebration",
  "Celebration decor reads as a theme when it repeats a colour and a shape rather than adding more objects: banners "
  "and backdrops set the frame, balloons and table pieces carry it, and the cake table stays the quiet centre. "
  "Clear the walls before you add to them."),

 ("household-supplies-decor",
  "Household decor is what survives daily use: storage that hides clutter, textiles that wash, and finishes that do "
  "not show every fingerprint. Buy for the room you actually keep, not the one styled for a photograph. Durability "
  "beats trend in every room you use."),

 ("christmas",
  "Christmas at home is decided by the tree and the lights: choose a tree that fits the ceiling once the topper is "
  "on, test the light run before it goes up, and store both in labelled boxes so next year starts from a known set."),

 ("seasonal-and-holiday",
  "Seasonal decor should change the room without re-furnishing it: swap textiles, wreaths and table pieces on a "
  "fixed palette, keep storage sized to the season, and retire what you did not put out last year. A box per season "
  "keeps the rotation quick."),

 ("holiday",
  "Holiday decorating starts from the room's existing palette rather than the calendar: warm metals with wood, cool "
  "lights with glass, and natural greenery everywhere, so the decorations belong to the house instead of fighting "
  "it. Store it by room, not by holiday."),

 ("string-lights",
  "String lights work when the run is planned before the first hook goes in: follow one line along the wall, the "
  "ceiling edge or the tree, keep the bulbs the same colour temperature, and hide the cable along that same route."),

 ("novelty-lighting",
  "Novelty lighting is a single accent, not a scheme: one lit shape per room, placed where the eye lands on "
  "entering, and switched on its own so the piece keeps its effect instead of becoming background. Keep it the "
  "only light in that corner."),
]

bad = []
for h, t in BLOCKS:
    n = len(t.split())
    digits = re.findall(r"\d", t)
    print("  %-34s %2d words  digits=%s" % (h[:34], n, "".join(digits) or "-"))
    if not (40 <= n <= 60) or digits:
        bad.append(h)
if bad:
    print("REJECT (word count or digit found):", bad)
    sys.exit(1)

q = '{ collections(first: 25, query: %s) { nodes { id handle productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, _ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, _ in BLOCKS if h not in nodes])
for h, _ in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-34s products %5d  block=%s" % (h[:34], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))
todo = [(h, t) for h, t in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t in todo:
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": NOTE})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
