# -*- coding: utf-8 -*-
"""Batch 2 of product meta descriptions (candidates #37-#66)."""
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
 "Vintage vanity set with two separate ceramic sinks and antique knobs, sized at 60 inches for a shared bath. Confirm the rough-in plumbing before it ships.",
 "Nightstand with one drawer, one open shelf and a reinforced top for a lamp or a stack of books. A tidy footprint beside a queen; check drawer pull clearance.",
 "Expandable black closet system from 69 to 118 inches with five shelves and four hanging rods. Builds a walk-in along one wall; measure the run first.",
 "Five-piece counter-height dining set for a compact kitchen. Tall seating keeps the room open underneath; check the chair pull-out against your island or wall.",
 "Vintage-style bathroom vanity with a ceramic sink in brown or blue, offered in 30 and 60 inch widths. Measure the alcove and check the faucet spread.",
 "Tall five-drawer dresser with narrow drawer fronts that fit a hallway or a tight bedroom wall. Vertical storage without a wide footprint; check drawer travel.",
 "White modular wood closet system with a built-in mirror. Configure shelving and rods to your wardrobe; measure ceiling height and fix the frame into studs.",
 "Thirty-inch bathroom vanity on rubber wood legs with a tempered glass top and soft-close doors. Check the drain and faucet hole spacing against your rough-in.",
 "Black five-piece dining set with a table and four chairs. A dark finish that anchors a small dining room; leave 30 inches behind each chair for pull-out.",
 "Floating nightstand in dark walnut with two open tiers. Wall-mounted so the floor stays clear in a small bedroom; fix it into studs at mattress height.",
 "Barrel-style oak nightstand with two drawers and a rounded front. Pairs with upholstered and wood beds; check the top height against your mattress.",
 "Wall-mounted 36-inch vanity with a ceramic sink and a shallow 16.25-inch cabinet that keeps a small bath open. Confirm the wall can carry a loaded vanity.",
 "Six-piece wood dining set that seats six with four chairs and a bench. The bench side needs clear wall space; measure the table run before delivery.",
 "Five-piece dining set for four with a wood table and four chairs. Sized for apartments and breakfast nooks; confirm 30 inches of pull-out behind each seat.",
 "Armoire with one large cabinet, two drawers and hanging space behind double doors. Wardrobe storage for rooms without closets; measure door swing and ceiling.",
 "Contemporary five-drawer chest in a black finish with metal knobs. A slim vertical profile for a bedroom wall; check drawer travel and wall clearance.",
 "Seven-piece antique black wood dining set with seating for six plus a server. A traditional silhouette for a formal room; measure the full footprint first.",
 "Nightstand with a single door cabinet and a flat top for a lamp. Closed storage hides clutter in a small bedroom; check the door swing against the bed.",
 "Tall round laundry hamper woven from water hyacinth with a lid. Holds a full load without showing it; keep it clear of damp, since natural fibre softens.",
 "Dresser with two drawers, two open shelves and a reinforced top on four legs. Doubles as a hallway console; check shelf depth against your baskets.",
 "Thirty-inch grey vanity with a ceramic sink and two full-extension soft-close drawers. The drawers reach the back, so nothing gets lost; verify faucet spread.",
 "Bathroom vanity with a ceramic sink and two full-extension drawers, in 30 and 60 inch widths. Full-extension slides reach the back; check the rough-in.",
 "Modern vanity with a ceramic sink in white or black, from 18 to 72 inches. Pick the width against your alcove, then confirm the faucet and drain layout.",
 "Six-drawer double dresser with a wide top for a mirror or a folded stack. Fits a primary bedroom wall; leave clearance for the drawers to open fully.",
 "Wall-mounted 24-inch vanity with a ceramic sink, two doors and a U-shaped shelf that clears the plumbing. Saves floor space in a powder room; fix to studs.",
 "Black five-drawer tall dresser with a pull-out system that brings each drawer's back forward. A vertical build for tight bedrooms; allow drawer travel.",
 "Sage green freestanding vanity at 48 inches with an integrated SMC sink and an 8-inch widespread faucet hole. Confirm your faucet is widespread first.",
 "Twenty-four-inch vanity with a ceramic sink on a solid wood frame and MDF cabinet. A compact fit for a powder room; check door swing and drain position.",
 "Thirty-six-inch white solid wood vanity with a sink, three drawers, a flip-out front and two soft-close doors. Check rough-in width and faucet spread.",
 "Thirty-inch vanity with a ceramic sink, soft-close hinges and a flip-down drawer front for the trap. Modern cabinet for a small bath; confirm drain height.",
]

pairs = list(zip(cands[36:36 + len(D)], D))
UPD = """mutation($product:ProductUpdateInput!){ productUpdate(product:$product){
 product{ id seo{description} } userErrors{field message} } }"""

plan, ok, err = [], 0, 0
for c, d in pairs:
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
io.open(BASE + r"\dist\product_meta_desc_batch2.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
