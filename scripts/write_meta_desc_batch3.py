# -*- coding: utf-8 -*-
"""Batch 3 of product meta descriptions (candidates #67-#96)."""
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
 "Black bar-height five-piece set: one tall table and four stools. Counter seating for a small kitchen; check the seat height against your countertop.",
 "White vanity with soft-close doors and drawers, offered from about 30 to 72 inches wide. Pick the width for your alcove, then confirm faucet spread.",
 "Eighteen-inch vanity with a ceramic sink, soft-close drawers and a divider organizer inside the door. Tight powder room; check door swing and drain.",
 "Twenty-four-inch vanity on a solid wood frame with a flip-out drawer face and two soft-close doors with shelves inside. Confirm drain height first.",
 "Four-piece bar table set with a built-in power outlet. Table plus seating for a kitchen corner or small apartment; check where a cord can reach.",
 "White dresser with four drawers and two cabinet doors under a flat top. Closed storage for linens and folded clothes; confirm the drawer travel.",
 "Modern white four-drawer dresser at 31.5 inches wide. Sized for a closet or a narrow bedroom wall; check that the drawers clear the door frame.",
 "Wall-mounted 36-inch vanity with a ceramic sink and soft-close doors and drawers. Floating install keeps the floor visible; fix the bracket into studs.",
 "Green wood vanity with a single soft-close door, in 30 or 36 inch widths. A narrow single-door cabinet for a hall bath; check the faucet spread.",
 "White freestanding vanity from about 48 to 96 inches with an integrated SMC sink. Long runs need a level floor; measure wall to drain first.",
 "Thirty-inch vanity with a ceramic sink, two soft-close doors, three drawers and a solid wood cabinet. Check the drain position against the drawer bank.",
 "Wardrobe with hanging rods, open shelves and two drawers in one frame. Builds a closet wall in a room without one; measure ceiling and door swing.",
 "Twenty-four-inch vanity with a ceramic sink, a soft-close door, a two-tier inner shelf and three drawers. Compact bath; confirm the faucet spread.",
 "Armoire with a full-height door, one drawer and a hinged drawer front with handles. Extra hanging and folded storage; check the door swing radius.",
 "Green solid wood vanity with a flip-out drawer front that clears the sink trap, in 24 to 36 inches. Confirm drain height and faucet spread first.",
 "Vanity with a ceramic sink in black or white and soft-close doors, at 24 or 36 inches. Two widths for a hall or primary bath; check the rough-in.",
 "Twenty-four-inch modern vanity on a solid wood frame with a ceramic sink and soft-close doors and drawers. Tight footprint; confirm drain clearance.",
 "Black thirty-inch vanity with a ceramic sink, two soft-close doors and three drawers. Dark finish for a small bath; check the drawers clear the trap.",
 "Wenge storage cabinet with four shelves and a mirror set into the door. Doubles as a dressing cabinet; check door swing and anchor it to the wall.",
 "Thirty-inch vanity with two soft-close doors, two drawers and an adjustable shelf behind them. Check the shelf height against bottles and the drain.",
 "Vanity with soft-close doors and drawers in white or blue, at 30 or 60 inches. Choose by alcove width, then confirm the faucet and drain layout.",
 "Thirty-inch vanity with two soft-close doors, two drawers and an adjustable shelf inside. A compact cabinet for a hall bath; verify the faucet spread.",
 None,  # 88: near-identical listing to #87, held back for dedupe instead of writing a lookalike meta
 "Thirty-six-inch wood vanity with a solid wood frame, two soft-close doors and four soft-close drawers. Check the drawer bank clears the sink trap.",
 "White twenty-four-inch vanity in MDF and rubberwood with a sink, two drawers and a cabinet with an adjustable shelf. Confirm drain spacing first.",
 "Seventy-one-inch tall armoire with four doors, three cabinet sections and two drawers. Storage for a room without a closet; measure ceiling height.",
 "Retro six-piece dining set on a 60-inch wood table with seating for six. Plan the room behind each chair for pull-out; measure the table run first.",
 "Tall eight-door armoire with a hanging rod and shelf storage behind the doors. Large capacity for a bedroom wall; confirm height to ceiling and trim.",
 "Sixty-inch vanity with two resin sinks, four doors, four drawers and two adjustable shelves. Double bath; confirm both faucet spreads and drains.",
 "Sixty-inch double vanity with resin sinks, four doors, four drawers and two adjustable shelves in an 18-inch deep cabinet. Check both drain centers.",
]

pairs = list(zip(cands[66:66 + len(D)], D))
print("pairs:", len(pairs))
UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id seo{description} } userErrors{field message} } }"""

plan, ok, err = [], 0, 0
for c, d in pairs:
    if not d:
        print("  SKIP %-52s (held for dedupe)" % c["handle"][:52]); continue
    d = " ".join(d.split())
    r = gql(UPD, {"product": {"id": c["id"], "seo": {"description": d}}})
    ue = r["data"]["productUpdate"]["userErrors"]
    got = ((r["data"]["productUpdate"]["product"] or {}).get("seo") or {}).get("description", "")
    if ue or got.strip() != d:
        print("  FAIL", c["handle"][:40], json.dumps(ue)[:90]); err += 1
    else:
        ok += 1
    plan.append({"id": c["id"], "handle": c["handle"], "chars": len(d), "desc": d})
    print("  %3d %-52s%s" % (len(d), c["handle"][:52], "" if len(d) <= 160 else "  <-- long"))
    time.sleep(0.12)

print("\nwritten: %d, errors: %d" % (ok, err))
io.open(BASE + r"\dist\product_meta_desc_batch3.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
