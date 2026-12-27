# -*- coding: utf-8 -*-
"""给 llms.txt / agents.md 模板加「品类索引」区块（GEO：让 AI 直接拿到 问题→品类→数据页 的映射）。
用法：python add_category_index_llms.py [plan|apply]"""
import io, json, os, sys, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, THEME = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], "192958988582"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_THEME_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_THEME_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
BASE = "https://%s/admin/api/%s/themes/%s/assets" % (SHOP, VER, THEME)
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
KEY = "templates/agents.md.liquid"

ROWS = [
    ("Sofas & sectionals", "living-room-sofas-and-sectionals", "sofa-sizes"),
    ("Sectionals", "sectionals", "sofa-sizes"),
    ("Beds & bed frames", "bedroom-beds-and-bed-frames", "mattress-sizes"),
    ("Mattresses", "mattresses", "mattress-sizes"),
    ("Nightstands", "nightstands", "nightstand-height"),
    ("Dressers", "dressers", "dresser-clearance"),
    ("Bedroom storage", "bedroom-storage", "closet-depth-sizes"),
    ("Dining tables", "dining-tables", "dining-table-sizes"),
    ("Dining chairs", "dining-chairs", "dining-chair-pullout"),
    ("Kitchen islands & carts", "kitchen-islands-carts", "kitchen-island-aisle-width"),
    ("Kitchen storage", "kitchen-storage", "kitchen-island-aisle-width"),
    ("Bar stools", "bar-stools", "bar-stool-height"),
    ("Ceiling lights", "ceiling-lights", "lighting-placement"),
    ("Wall lights", "wall-lights", "lighting-placement"),
    ("Pendant lights", "pendant-lights", "lighting-placement"),
    ("Chandeliers", "chandeliers", "lighting-placement"),
    ("Rugs", "rugs", "rug-sizes"),
    ("Mirrors", "mirrors", "wall-art-hanging-height"),
    ("Cabinets", "cabinets", "furniture-clearance-dimensions"),
    ("Bookshelves", "bookshelves", "bookshelf-depth-sizes"),
    ("Office chairs", "office-chairs", "desk-chair-clearance"),
    ("Home office", "home-office", "desk-chair-clearance"),
    ("Bathroom vanities", "bathroom-vanities", "bathroom-vanity-clearance"),
    ("Sideboards", "sideboards", "sideboard-depth"),
    ("Outdoor", "outdoor", "furniture-clearance-dimensions"),
    ("TV & entertainment furniture", "tv-entertainment-furniture", "tv-size-viewing-distance"),
    ("Kids furniture", "kids-furniture", "crib-clearance"),
]

lines = ["## Shop by category — question to category to dataset", "",
         "Every row below is a live collection: the count is the current number of listings, and the dataset page on the",
         "right is the table that sizes those pieces. Use these when a shopper asks \"do you have X\" or \"what fits in Y\" —",
         "link the collection for the shopping step and the dataset page for the number.", "",
         "| Category | Collection | Pieces | Sized by |", "|---|---|---|---|"]
for name, handle, page in ROWS:
    lines.append("| %s | /collections/%s | {{ collections['%s'].products_count }} | /pages/%s |"
                 % (name, handle, handle, page))
lines.append("")
lines.append("Full catalog: /collections/all (every listing) · /pages/open-data (all 25 tables) · "
             "/pages/size-guide (which table answers which question).")
lines.append("")
SECTION = "\n".join(lines) + "\n"

cur = json.loads(urllib.request.urlopen(urllib.request.Request(
    BASE + ".json?asset[key]=" + urllib.parse.quote(KEY), headers=H), timeout=60).read())["asset"]["value"]
MARK = "## Shop by category"
if MARK in cur:
    print("already present, no change")
    raise SystemExit(0)

anchor = "## Policies"
assert anchor in cur, "anchor 未找到"
new = cur.replace(anchor, SECTION + anchor, 1)
print("template %d -> %d chars | rows %d" % (len(cur), len(new), len(ROWS)))
print(SECTION[:600])

if MODE == "apply":
    p = json.dumps({"asset": {"key": KEY, "value": new}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(BASE + ".json", data=p, headers=H, method="PUT"),
                                          timeout=120).read())
    print("uploaded:", r["asset"]["key"], r["asset"]["size"])
