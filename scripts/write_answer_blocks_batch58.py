# -*- coding: utf-8 -*-
"""答案块第五十八批（batch 58）：2 数字 + 8 定性。用法: python scripts\write_answer_blocks_batch58.py [inspect|apply]"""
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
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-15."
            % (table, len(rows_of(table)), page))


NOTE = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
        "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.")

BLOCKS = [
 ("platform-beds-king",
  "A king platform takes a 76 by 80 in mattress and needs 36 in at the foot, while a California king swaps to 72 by "
  "84, so check the room at 140 by 119 before the frame arrives. Measure the stair turn as well.",
  "mattress-sizes.csv", "/pages/mattress-sizes"),

 ("china-cabinets-and-hutches",
  "A hutch adds another wall to the dining room, so budget 30 in of chair pull-out, 6 in clear behind a seated "
  "diner, and 60 in from table edge to wall wherever people also have to pass. Draw the hutch on the plan first.",
  "dining-chair-pullout.csv", "/pages/dining-chair-pullout"),

 ("wreaths-garlands-and-swags-swag",
  "A swag is bought by the drop it has to cover: a fabric that holds a curve without sagging between hooks, a "
  "length measured down the frame rather than guessed, and a fixing that does not mark the door. Steam the fabric straight out of the pack.",
  None, None),

 ("holiday-occ-party",
  "New Year party pieces are bought by the room they fill: a table cover that wipes clean after a spill, glassware "
  "that stacks in the cupboard, and a count that matches the seats rather than the guest list. Rent the extra glasses instead of buying.",
  None, None),

 ("dried-flowers",
  "Dried stems are bought by the light they land in: a colour that survives a sunny window, a stem stiff enough to "
  "stand without wire, and a vase narrow enough that the heads stay above the rim. Keep them out of the steamy bathroom.",
  None, None),

 ("sleeping-bags-and-pads",
  "A sleeping bag and pad are bought by the temperature they will meet: a rating below the coldest night, a pad "
  "thick enough for a hard floor, and a packed size that fits the bag you carry. Test the zip before the trip.",
  None, None),

 ("blankets-and-throws-weighted",
  "A weighted blanket is bought by body weight rather than bed size: a mass you can still move under in your sleep, "
  "a cover that stays on the bed, and a wash routine the fabric will survive. Ask about the wash before you buy.",
  None, None),

 ("wind-chimes-and-bells",
  "A wind chime is bought by the wall it hangs on: a length clear of a door swing, a metal that does not rust in "
  "coastal air, and a tone the neighbours will not mind at two in the morning.",
  None, None),

 ("ceiling-fan-light-kits",
  "A fan light kit is bought by the fan already on the ceiling: a fitter that matches the housing, a wattage the "
  "pull chain can handle, and a shade that does not drop light straight into a bed. Check the housing diameter first.",
  None, None),

 ("string-and-led-strip-lights-halloween",
  "Halloween string lights are bought by the weather they hang in: a lead long enough to reach the socket, a driver "
  "that survives a damp evening, and a colour that matches the porch rather than the shop. Hang the driver above the puddle line.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-44s %2d words  digits=%-20s %s" % (h[:44], n, digits or "-", tb or "QUAL"))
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
        print("  %-44s products %5d  block=%s" % (h[:44], n["productsCount"]["count"],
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
