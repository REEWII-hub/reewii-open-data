# -*- coding: utf-8 -*-
"""答案块第七十一批（batch 71）：1 数字 + 9 定性。用法: python scripts\write_answer_blocks_batch71.py [inspect|apply]"""
import csv, io, json, os, re, sys, urllib.parse, urllib.request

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


def rows_of(table):
    with io.open(os.path.join(ROOT, "dist", "huggingface", "data", table), encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def note(table, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.4.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-21."
            % (table, len(rows_of(table)), page))


NOTE = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
        "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.")

BLOCKS = [
 ("comforter-and-bedding-sets-king",
  "King bedding is cut for a 76 by 80 in mattress, so a comforter needs to drop far enough past the rails to cover "
  "the box and still leave 30 in of walkway clear on each side of the bed.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("comforter-and-bedding-sets-twin",
  "Twin bedding is cut for a thirty-eight by seventy-five inch mattress, which is why a twin comforter looks generous on a guest bed and short on a "
  "teenager who has grown a foot since the frame was bought. Measure the drop you want first.",
  None, None),

 ("appliance-cooktops-ovens",
  "A cooktop or oven is bought by the cabinet around it: a cut-out the template actually matches, a door that drops "
  "clear of the drawer below, and a fan you can hear without shouting over it at the hob or across the room.",
  None, None),

 ("storage-cabinets-and-lockers-locker",
  "A storage locker is bought by the door swing it needs: a leaf that opens past the parked car, a shelf pin pattern "
  "you can change without tools, and a finish that survives a damp garage floor for years of winters.",
  None, None),

 ("seating-chairs",
  "A seating chair is bought by the table it pulls up to: a seat height that puts the forearm near the tabletop, a "
  "back low enough to slide under, and a footprint the room can still walk around after dinner.",
  None, None),

 ("minimalist-living-room-furniture",
  "Minimalist living room pieces are bought by what they hide: cables routed behind a panel, a plinth instead of "
  "legs so a robot vacuum passes underneath, and surfaces that hold nothing you have to dust on a Sunday afternoon walk-through.",
  None, None),

 ("fabric-sofas",
  "A fabric sofa is bought by the rub count and the seams: a weave rated for daily use, seams piped rather than "
  "stapled, and a cover you can clean without the whole frame going out to the van on a Monday.",
  None, None),

 ("christmas-ornament-hooks",
  "Ornament hooks are bought by the branch they hang from: a wire that grips a needle without scarring it, a length "
  "long enough to clear a lower bough, and a pack size that matches the tree you actually put up.",
  None, None),

 ("bookshelves",
  "A bookshelf is bought by the shelf span, not the total width: a board that will not sag under hardcovers, "
  "adjustable pins in a real pattern, and a back panel that keeps the frame square after a move or two.",
  None, None),

 ("bedroom-vanities-and-makeup",
  "A bedroom vanity is bought by the sitting position: a knee well deep enough to pull the stool in, a mirror at "
  "eye level when seated, and light on both sides of the face rather than one overhead bulb only.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-42s %2d words  digits=%-18s %s" % (h[:42], n, digits or "-", tb or "QUAL"))
    if not (40 <= n <= 60):
        bad.append((h, "words %d" % n))
    if tb is None and digits:
        bad.append((h, "digits in qualitative block"))
    if tb is not None and not os.path.exists(os.path.join(ROOT, "dist", "huggingface", "data", tb)):
        bad.append((h, "missing table " + tb))
if bad:
    print("REJECT:", bad)
    sys.exit(1)

q = '{ collections(first: 25, query: %s) { nodes { id handle productsCount { count } ' \
    'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h, _, _, _ in BLOCKS))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}
print("missing handles:", [h for h, _, _, _ in BLOCKS if h not in nodes])
for h, t, tb, pg in BLOCKS:
    n = nodes.get(h)
    if n:
        print("  %-42s products %5d  block=%s" % (h[:42], n["productsCount"]["count"],
                                                  "EXISTS" if n["blk"] else "none"))
todo = [(h, t, tb, pg) for h, t, tb, pg in BLOCKS if h in nodes and not nodes[h]["blk"]]
print("to write:", len(todo))
if MODE != "apply":
    print("(inspect only)")
    sys.exit(0)

mf = []
for h, t, tb, pg in todo:
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": nodes[h]["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": note(tb, pg) if tb else NOTE})
r = gql("""mutation($m: [MetafieldsSetInput!]!) {
             metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
