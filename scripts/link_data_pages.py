# -*- coding: utf-8 -*-
"""给 25 个数据页补“下游品类”内链块（幂等）。用法：python link_data_pages.py [apply|verify]"""
import io, json, os, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
MARK = "<!-- rw-table-shop -->"
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


cols = json.load(io.open(os.path.join(ROOT, "dist", "_collections_dump.json"), encoding="utf-8"))
ids = set(json.load(io.open(os.path.join(ROOT, "dist", "_coll_ids.json"), encoding="utf-8")).keys())

MAP = {
    "bar-stool-height": (["bar-stool", "counter-height", "stool", "bar-table"], "stool and counter seating"),
    "bathroom-vanity-clearance": (["bathroom-vanit", "vanity", "bathroom"], "bathroom vanities"),
    "bedroom-circulation": (["bedroom", "bed", "dresser"], "bedroom case goods"),
    "bookshelf-depth-sizes": (["bookshelf", "shelf", "bookcase"], "bookshelves and bookcases"),
    "closet-aisle": (["wardrobe", "closet", "storage"], "wardrobes and closet storage"),
    "coffee-table-sizes": (["coffee-table", "coffee", "side-tables", "table"], "coffee and side tables"),
    "crib-clearance": (["crib", "nursery", "baby"], "nursery furniture"),
    "curtain-rod-length": (["curtain", "drape", "window"], "curtains and hardware"),
    "desk-chair-clearance": (["desk", "office-chair", "home-office"], "desks and office chairs"),
    "dining-chair-pullout": (["dining-chair", "chair", "dining"], "dining chairs"),
    "dining-table-sizes": (["dining-table", "dining", "kitchen-table"], "dining tables"),
    "doorway-stair-clearance": (["sofa", "wardrobe", "furniture", "sectional"], "large-piece deliveries"),
    "dresser-clearance": (["dresser", "bedroom"], "dressers and chests"),
    "furniture-clearance-dimensions": (["living-room", "sofa-and", "accent", "console"], "clearance-critical pieces"),
    "kitchen-island-aisle-width": (["kitchen-island", "island", "kitchen"], "kitchen islands and carts"),
    "laundry-clearance": (["laundry", "washer", "storage"], "laundry room fittings"),
    "lighting-placement": (["pendant", "lighting", "chandelier", "lamp"], "pendants, sconces and lamps"),
    "mattress-sizes": (["mattress", "bed-frame", "bedroom", "bed"], "beds and mattresses"),
    "nightstand-height": (["nightstand", "bedside", "bedroom"], "nightstands"),
    "rug-sizes": (["rug", "area-rug", "runner"], "rugs by room"),
    "sideboard-depth": (["sideboard", "buffet", "console", "entryway"], "sideboards and consoles"),
    "sofa-sizes": (["sofa", "sectional", "loveseat", "couch"], "sofas and sectionals"),
    "tv-size-viewing-distance": (["tv-stand", "entertainment", "media"], "TV and media furniture"),
    "wall-art-hanging-height": (["wall-art", "art", "mirror", "frame"], "wall art and mirrors"),
    "closet-depth-sizes": (["wardrobe", "closet", "storage"], "wardrobes and closet systems"),
}

pages, cur = [], None
while True:
    after = ', after: "%s"' % cur if cur else ""
    d = gql('{ pages(first: 50%s) { pageInfo { hasNextPage endCursor } nodes { id handle title body } } }' % after)["pages"]
    pages += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

plan = []
for p in pages:
    if p["handle"] not in MAP:
        continue
    keys, label = MAP[p["handle"]]
    picks = []
    for c in cols:
        if c["handle"] not in ids or c["count"] < 3:
            continue
        if any(k in c["handle"] for k in keys):
            picks.append(c)
    picks = sorted(picks, key=lambda x: -x["count"])
    seen_t, uniq = set(), []
    for c in picks:
        key = c["title"].strip().lower()
        if key in seen_t:
            continue
        seen_t.add(key)
        uniq.append(c)
    picks = uniq[:5]
    if not picks:
        print("  no picks for", p["handle"])
        continue
    items = "".join('<li><a href="/collections/%s">%s</a> (%d pieces)</li>'
                    % (c["handle"], c["title"].replace("&", "and"), c["count"]) for c in picks)
    block = ('<h2>Shop %s</h2><p>These categories are sized with the numbers on this page. Every listing states '
             'width, depth and height, and the fit note names the clearance the piece needs.</p><ul>%s</ul>'
             '<p>How to quote these figures: <a href="/pages/cite-reewii-open-data">Cite the ReeWii Open Data</a>. '
             'All 25 tables: <a href="/pages/open-data">ReeWii Open Data</a>.</p>' % (label, items))
    plan.append({"id": p["id"], "handle": p["handle"], "has_mark": MARK in (p["body"] or ""),
                 "body_len": len(p["body"] or ""), "block": block, "picks": [c["handle"] for c in picks]})

print("pages to link:", len(plan), "| already marked:", sum(1 for p in plan if p["has_mark"]))
for p in plan[:3]:
    print("\n---", p["handle"], p["body_len"], p["picks"])
    print(re.sub(r"<[^>]+>", "", p["block"])[:260])

if MODE == "apply":
    MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
      page { handle } userErrors { field message } } }'''
    ok, bad = 0, []
    for p in plan:
        if p["has_mark"]:
            continue
        full = None
        for q in pages:
            if q["handle"] == p["handle"]:
                full = q["body"] or ""
        body = full + "\n" + MARK + "\n" + p["block"]
        r = gql(MUT, {"id": p["id"], "page": {"body": body}})["pageUpdate"]
        if r["userErrors"]:
            bad.append((p["handle"], r["userErrors"]))
        else:
            ok += 1
    print("APPLIED ok:", ok, "| failed:", len(bad))
    for x in bad[:5]:
        print("  FAIL", x)

if MODE == "verify":
    for p in plan:
        cur = next((q for q in pages if q["handle"] == p["handle"]), None)
        print("  %-30s marker %s" % (p["handle"], "PASS" if cur and MARK in (cur["body"] or "") else "FAIL"))
