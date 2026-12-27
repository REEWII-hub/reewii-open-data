# -*- coding: utf-8 -*-
"""答案块第六十四批（batch 64）：10 定性。用法: python scripts\write_answer_blocks_batch64.py [inspect|apply]"""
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
 ("glam-chair",
  "A glam accent chair is bought by the corner it fills: a back low enough not to block the sightline, a finish that "
  "takes a handprint rather than showing it, and a seat you can rise from without pushing off the arms.",
  None, None),

 ("fall-front-door",
  "A fall front door is dressed by the weather it faces: a wreath on a hook that clears the paint, a mat that takes "
  "wet leaves, and a lantern lit before the first guest rings the bell. Test the hook with the door shut.",
  None, None),

 ("storage-garage-and-utility",
  "Garage and utility storage is bought by the ceiling it works under: shelves deep enough for a box but not for a "
  "car door, hooks rated for a ladder, and a floor coating that grips when wet underfoot. Measure the door swing first.",
  None, None),

 ("novelty-lamps-booklight",
  "A book light is bought by the page it lights: a clip that grips a hardback without marking it, a warmth that does "
  "not wake the person beside you, and a battery that outlasts a whole chapter at the lowest setting.",
  None, None),

 ("mixers",
  "A stand mixer is bought by the bowl it has to fill: a head that clears the counter over it, a motor that holds "
  "through stiff dough, and an attachment hub you will actually use rather than store in a drawer.",
  None, None),

 ("living-clocks",
  "A living room clock is bought by the wall it hangs on: a face readable from the sofa rather than the doorway, a "
  "tick quiet enough to sit under, and a size scaled to the wall rather than the room.",
  None, None),

 ("fondue",
  "A fondue set is bought by the table it sits on: a pot that holds heat without scorching, forks long enough to "
  "keep hands clear, and a burner that stays stable when someone reaches across the table for more bread.",
  None, None),

 ("cookie-presses",
  "A cookie press is bought by the dough you make: a barrel that takes a stiff mix, discs that release cleanly, and "
  "a trigger that does not tire a hand halfway through a full tray of stiff cookie dough. Chill the dough first.",
  None, None),

 ("waste",
  "A waste bin is bought by the room it hides in: a lid that closes without a bang, a liner that does not show at "
  "the rim, and a pedal you can reach while your hands are full of scraps.",
  None, None),

 ("accent-chairs-wood",
  "A wooden accent chair is bought by the floor under it: glides that do not scratch, a seat height that matches "
  "the table it joins, and a frame that still stays tight after a full season of daily use at that table.",
  None, None),
]

bad = []
for h, t, tb, pg in BLOCKS:
    n = len(t.split())
    digits = "".join(re.findall(r"\d", t))
    print("  %-46s %2d words  digits=%-20s %s" % (h[:46], n, digits or "-", tb or "QUAL"))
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
        print("  %-46s products %5d  block=%s" % (h[:46], n["productsCount"]["count"],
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
