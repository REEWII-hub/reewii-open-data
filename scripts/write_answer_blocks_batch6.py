# -*- coding: utf-8 -*-
"""Batch 6: 选点依据换成 GA4 AI 落地流量（集合分 = 集合内商品页上的 AI 会话之和），
但只用「有对应数据表、且块内每个数字都能逐格对回」的集合；没有表的类目（照明/圣诞等）不写。"""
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


def note(table, rows, page):
    return ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, %s (%d rows, v2.2.0, "
            "concept DOI 10.5281/zenodo.25243603), table page %s; verified 2026-12-20." % (table, rows, page))


# (handle 前缀, 块正文, 表文件, 行数, 数据页, AI 会话)
BLOCKS = [
 ("bath-and-laundry-bath-vanities-and-fixtures",
  "A vanity needs 48 in of clear floor in front, measured with the door open. A 36 in single vanity in a "
  "five by eight foot bath leaves 44 in once its 30 in door swings; a 48 in double vanity in a six by "
  "nine foot bath leaves 54 in and clears it.",
  "bathroom-vanity-clearance.csv", 10, "/pages/bathroom-vanity-clearance", 39),

 ("bedroom-dressers-and-nightstands",
  "A dresser drawer needs 21 to 23 in of pull-out plus a 30 in walkway, so room depth runs 69 to 73 in in "
  "front of an 18 to 20 in deep case. Keep 12 in beside it, or 24 in beside a chest over 40 in tall so "
  "the top drawer opens from the side.",
  "dresser-clearance.csv", 8, "/pages/dresser-clearance", 23),

 ("home-d-cor-wall-decor-and-signs",
  "Art centers at 57 in, but the furniture under it wins. Over an 84 in sofa with a 32 in back and an 8 in "
  "gap the center lands at 55 in, on a 30 in tall piece 56 to 63 in wide. A queen headboard pushes that "
  "center to 68 in.",
  "wall-art-height.csv", 10, "/pages/wall-art-hanging-height", 23),

 ("bath-and-laundry-laundry",
  "A 27 in front-load washer needs 29 in of width and 72 in of depth: 30 in of cabinet, 6 in at the back, "
  "36 in of door swing. Cut the front to 24 in and depth drops to 60 in. A side-by-side pair needs 57 in "
  "wide and 66 in deep.",
  "laundry-clearance.csv", 13, "/pages/laundry-clearance", 9),

 ("home-office-desk-chairs",
  "A desk chair needs 42 in of pull-out and 36 in to pass behind it, so a 24 in deep desk wants 102 in of "
  "room depth, a 30 in deep desk 108 in, and a corner L-desk 138 in. Knees need 14 in under a 30 in top.",
  "desk-chair-clearance.csv", 8, "/pages/desk-chair-clearance", 13),

 ("bar-stools-and-counter-stools",
  "A seat sits 10 to 12 in below its surface: 24 to 26 in at a 36 in counter, 28 to 30 in at a 42 in bar, "
  "18 to 19 in at a 30 in table. A 26 in stool under a 42 in bar leaves 16 in of gap and reads too low.",
  "bar-stool-height.csv", 13, "/pages/bar-stool-height", 3),
]

bad = [(h, len(t.split())) for h, t, _, _, _, _ in BLOCKS if not (40 <= len(t.split()) <= 60)]
for h, t, _, _, _, _ in BLOCKS:
    print("  %-46s %d words" % (h[:46], len(t.split())))
if bad:
    print("OUT OF RANGE, abort:", bad)
    raise SystemExit

SCORE = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collection_ai_score.json", encoding="utf-8"))["score"]
resolved = []
for h, t, tbl, rows, page, ai in BLOCKS:
    cand = [k for k in SCORE if k.startswith(h)]
    pick = h if h in SCORE else (cand[0] if cand else None)
    print("resolve %-46s -> %s" % (h[:46], pick))
    if pick:
        resolved.append((pick, t, tbl, rows, page, ai))

q = '{ collections(first: 20, query: %s) { nodes { id handle } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h, *_ in resolved))
ids = {n["handle"]: n["id"] for n in gql(q)["collections"]["nodes"]}
print("missing:", [h for h, *_ in resolved if h not in ids])

mf = []
for h, t, tbl, rows, page, ai in resolved:
    if h not in ids:
        continue
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_block",
               "type": "multi_line_text_field", "value": t})
    mf.append({"ownerId": ids[h], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": note(tbl, rows, page)})

if mf:
    r = gql("""mutation($m: [MetafieldsSetInput!]!) {
                 metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
    print("userErrors:", r["metafieldsSet"]["userErrors"], "written:", len(r["metafieldsSet"]["metafields"]))
