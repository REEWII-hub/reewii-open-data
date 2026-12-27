# -*- coding: utf-8 -*-
"""Batch 1 (v2): write meta descriptions by product id (handles were truncated in the dump)."""
import io, json, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


cands = json.load(io.open(BASE + r"\dist\meta_desc_candidates.json", encoding="utf-8"))

D = [
 "A freestanding white wood closet system that builds a walk-in wardrobe without drywall work. Rods, shelves and drawers in one frame; check ceiling height first.",
 "Modern bedside table with built-in LED lighting and two drawers, sized for a queen or king bed. Soft light at midnight, solid storage for whatever lands on top.",
 "Espresso wood dining set with blue fabric chairs finished in nailhead trim. A dark table with a quieter chair colour; measure the walkway before adding chairs.",
 "Wall-mounted white wood closet system that opens floor space under the hanging rod. Suits narrow bedrooms and entry walls; fix into studs, not drywall anchors.",
 "Two-door closet wardrobe with four fixed shelves for folded stacks and bins. Compact footprint for a small bedroom, dorm or hallway; check the door swing first.",
 "Dark-wash wood dining table on four turned legs with blue chairs. Seats four without crowding a standard dining room; leave 30 inches behind each chair.",
 "Oak wall-mounted closet system with hanging space and shelves that frees up floor area. Works in a small bedroom or mudroom; anchor to studs, check clearance.",
 "Six-piece wooden dining set that seats six around one table. Solid build for weekday meals and holidays; measure for 36 inches of clearance on every side.",
 "Nightstand with two drawers plus a concealed shelf for what you would rather not see. Sits at standard bed height; check the drawer pull clearance to the wall.",
 "Counter-height five-piece set: one table and four chairs at 36-inch height. Good for a kitchen that wants seating without a full dining footprint; check legroom.",
 "Cherry-finish nightstand in a transitional profile with storage drawers and a cabinet top. Sized for standard bed heights; measure the gap to your mattress.",
 "Grey five-piece wooden dining set for four. A neutral finish that hides everyday scuffs and works with most floors; leave 30 inches behind each chair.",
 "Six-piece dining set built around a solid wood table with four side chairs and one bench. The bench tucks away to save floor space; check its length to the table.",
 "Wenge-finish storage cabinet with five open shelves for books and display pieces. A low, modern footprint for a living room wall or office; anchor it if it is tall.",
 "Two dining chairs in a grey and white two-tone finish. A pair works at the ends of an existing table; measure seat height against your table apron first.",
 "Two-drawer nightstand with a flat top for a lamp and a book. Standard bedside height that pairs with most beds; check the drawer front clears your frame.",
 "Three-drawer dresser with a broad top for a mirror or tray. Compact enough for a guest room or a narrow wall; leave a few inches behind it for cords.",
 "Two bar stools in grey and white with a back and a footrest. Pair them with a 42-inch bar; seat height should leave 10 to 12 inches of legroom.",
 "Black nightstand with two open shelves on four legs, sized to double as an end table. Open storage keeps a small bedroom from feeling closed in; check shelf height.",
 "Armoire with double doors, a full hanging rod and two drawers at the base. Fits a rented room where closets are shallow; measure door swing and ceiling height.",
 "Three-piece dining set with a drop-leaf table and two chairs in natural and tan. The leaf folds down to save space in a studio; check the folded width.",
 "Tall two-door wardrobe at 66.9 inches with a wenge finish. Vertical storage for a narrow bedroom wall; anchor it and check the top clears any ceiling fixture.",
 "Six-drawer dresser with a wide top for a bedroom, hallway or living room. Deep drawers hold folded stacks; check the drawer travel against your wall clearance.",
 "Tall five-drawer dresser with a pull-out system that reaches the back of each drawer. Vertical footprint for small bedrooms; leave space for drawer travel.",
 "Corner armoire with double doors and interior shelves that turns a dead corner into storage. Space-saving for small bedrooms; measure both wall runs first.",
 "Counter-height six-piece farmhouse set with a 20-inch lazy Susan built into the table. Seats a family without a dining room; check light and ceiling height.",
 "White armoire with double doors, a hanging rod and two lower drawers. Wardrobe storage for a room without a closet; measure the door swing and floor clearance.",
 "Two-door armoire with a hanging rod and an upper storage shelf. Compact wardrobe for a bedroom or entry; check the rod height against your longest garments.",
 "Light grey three-drawer dresser with a reinforced top for a lamp, mirror or TV. A narrow footprint for small bedrooms; measure depth against your walkway.",
 "Minimalist storage cabinet with five shelves behind glass doors. Displays books and ceramics without dust; check the glass door swing in a tight hallway.",
 "Black two-drawer nightstand with storage drawers and a clean bedroom profile. Pairs with dark or light frames; confirm the top height against your mattress.",
 "Gray five-piece wooden dining set for four, finished for everyday use. A neutral tone that suits most floors; leave 30 inches behind each chair for pull-out.",
 "Two counter-height chairs in white and grey linen with a footrest and wooden frame. Pair with a 36-inch counter; check seat height against your island overhang.",
 "Contemporary six-piece dining set with a natural-finish table, four padded side chairs and a bench. Seats six; the bench side needs clear wall space.",
 "Six-drawer dresser at 46.5 inches wide with room for folded clothes and linens. The wide top doubles as a display surface; check doorway width on delivery.",
 "Espresso wood counter-height dining set with blue fabric nailhead stools. Raises the table to bar height for small kitchens; confirm counter and stool heights.",
]

pairs = list(zip(cands[:len(D)], D))
UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id seo{description} } userErrors{field message} } }"""

plan, ok, err, long_ = [], 0, 0, 0
for c, d in pairs:
    d = " ".join(d.split())
    L = len(d)
    if L > 160:
        long_ += 1
    r = gql(UPD, {"product": {"id": c["id"], "seo": {"description": d}}})
    ue = r["data"]["productUpdate"]["userErrors"]
    got = ((r["data"]["productUpdate"]["product"] or {}).get("seo") or {}).get("description", "")
    if ue or got.strip() != d:
        print("  FAIL", c["handle"][:40], json.dumps(ue)[:90]); err += 1
    else:
        ok += 1
    plan.append({"id": c["id"], "handle": c["handle"], "chars": L, "desc": d})
    print("  %3d %-50s%s" % (L, c["handle"][:50], "" if L <= 160 else "  <-- long"))
    time.sleep(0.12)

print("\nwritten: %d, errors: %d, over 160: %d" % (ok, err, long_))
io.open(BASE + r"\dist\product_meta_desc_batch1.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
