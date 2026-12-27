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
 ("christmas-trees-and-toppers",
  "Tree and topper are chosen together: the tree's top branch decides the topper weight, the ceiling gap decides "
  "the height, and the stand has to fit the trunk before either goes in the car. Measure the room first. A tree "
  "that fails the ceiling check is a return."),

 ("christmas-tree-toppers",
  "A topper has to sit on the top branch without a second anchor: finials hang, stars straddle, and lights wrap. "
  "Match it to the tree's own branch strength and to the light colour already on the tree, never to the photo you "
  "saw."),

 ("bath-pillow",
  "A bath pillow only works if it clears the tub edge: suction cups need a flat dry wall, a strap needs a rim to "
  "hook over, and the cushion has to sit where your neck actually lands when the tub is full."),

 ("bath-pillows",
  "Two pillow shapes cover most tubs: a wedge for a straight-backed soak and a roll for reclining against the sloped "
  "end. Pick by the tub's rim and your neck height rather than by colour, then check the suction holds when wet."),

 ("holiday-light-storage",
  "Light storage is a January problem: wind each run onto a reel, label it with the room it came from, and keep "
  "reels in a box that fits the shelf. Tangled runs cost more time next season than the lights cost to buy."),

 ("tree-toppers-collars",
  "A topper collar is what keeps a heavy finial upright on a soft top branch: the collar spreads the load, the "
  "topper sits inside it, and the light cord runs down the back of the tree instead of across the front."),

 ("stockings-and-tree-skirts",
  "Stockings and skirt are the same purchase: the skirt hides the stand, the stockings hang from the mantel or the "
  "rail, and both should repeat the tree's fabric or colour so the base of the tree and the hearth read as one "
  "corner."),

 ("party-and-celebration-banners-and-photo-props",
  "Banners and photo props do different jobs: the banner marks the room from the doorway, the props give guests "
  "something to hold. Hang the banner at eye level on the wall people face, and keep props in a basket near the "
  "light."),

 ("photobooth-props",
  "Photo props are chosen for the camera, not the table: hold-ups read at chest height, headwear reads against the "
  "wall, and anything with text has to face the lens. Keep the set small enough that guests pick without sorting. "
  "A basket beats a pile."),

 ("christmas-stockings",
  "Stockings hang by the fireplace or along a stair rail, and the row should match the people in the house rather "
  "than the wall: keep the hooks level, let each stocking hang free of the one beside it, and label the cuffs."),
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
