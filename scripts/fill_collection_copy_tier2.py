# -*- coding: utf-8 -*-
"""Tier-2 collection copy: only the two collections whose contents actually match
their name (disposable-cookware, living-room-cozy).

  python fill_collection_copy_tier2.py --dry | --apply
"""
import http.client, io, json, os, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LOG = os.path.join(ROOT, "reewii-open-data", "dist", "collection-copy.log")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90); C.set_tunnel(HOST, 443)
_b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
      % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=_b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    io.open(LOG, "a", encoding="utf-8").write(line + "\n")


COPY = {
"disposable-cookware": {
 "seo_title": "Disposable Aluminum Foil Pans with Lids | ReeWii",
 "seo_desc": "Aluminum foil pans in 9x13, 8x8 and small 1.5 lb sizes, sold in packs with lids - oven and freezer safe, sized for roasting and takeout.",
 "html": """<p>Disposable cookware here means aluminum foil pans and trays, usually sold in packs with lids: the 9x13 roasting size, 8x8 and 10x7.5 squares, and small 1.5 lb pans for sides, leftovers, or a single serving.</p>
<p>Two numbers decide whether a pan does its job. The first is the inside dimension, because a 9x13 foil pan is shallower than a 9x13 glass baking dish and will not hold the same volume of batter. The second is whether a lid is included and what kind - clear plastic snap lids for transport and cold storage, board lids for stacking. Pack counts are listed per item, from 10 up to 60, and both oven and freezer ratings are stated on the listing.</p>
<ul>
<li>9x13 foil pans for roasting, lasagna, and catering trays</li>
<li>8x8 and 10x7.5 square pans with clear lids</li>
<li>Small 1.5 lb pans for sides and single portions</li>
<li>Multi-size combo packs for one-off events</li>
</ul>
<p>Pan depth and rack clearance still matter when a foil pan goes into a home oven - see the <a href="https://reewii.com/pages/kitchen-island-aisle-width">kitchen planning numbers</a> for the surrounding clearances.</p>""",
},
"living-room-cozy": {
 "seo_title": "Cozy Throw Pillow Covers & Blankets | ReeWii",
 "seo_desc": "Velvet, chenille, boucle and faux leather pillow covers in 18x18, 20x20, 22x22 and 12x20 lumbar, plus throws - sets of two, covers only.",
 "html": """<p>Cozy living room textiles means the layer you swap without buying furniture: decorative pillow covers in velvet, chenille, boucle and faux leather, plus throw blankets that match them.</p>
<p>Almost every listing here is a cover, not a filled pillow. Match the cover to the insert you already own - an 18x18 cover takes an 18x18 insert, and going one size up on the insert fills the corners. The standard sizes are 18x18, 20x20, 22x22 and a 12x20 lumbar, sold in sets of two. Check whether the back is the same fabric or a plain linen panel, and whether the closure is a hidden zipper, because that decides whether the cover survives a wash.</p>
<ul>
<li>Velvet and chenille covers in 18x18, 20x20 and 22x22</li>
<li>Textured boucle and faux leather lumbar covers, 12x20</li>
<li>Farmhouse plaid and checkered covers, sets of two</li>
<li>Throw blankets to layer over a sofa or chair</li>
</ul>
<p>Before you add pillows, check what the seating needs: the <a href="https://reewii.com/pages/sofa-sizes">sofa size guide</a> covers seat depth and how many people fit, and the <a href="https://reewii.com/pages/rug-sizes">rug size guide</a> sets the floor plan around it.</p>""",
},
}

MUT = """mutation($input: CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle seo{title description} descriptionHtml } userErrors{ field message } } }"""
QID = """query($h:String!){ collectionByHandle(handle:$h){ id descriptionHtml seo{title} } }"""

for handle, c in COPY.items():
    d = gql(QID, {"h": handle})
    col = d["data"]["collectionByHandle"]
    if not col:
        log("MISSING " + handle); continue
    log("PLAN %-20s old=%dB new=%d words" % (handle, len(col["descriptionHtml"] or ""),
                                              len(c["html"].split())))
    if "--apply" not in sys.argv:
        continue
    d = gql(MUT, {"input": {"id": col["id"], "descriptionHtml": c["html"],
                            "seo": {"title": c["seo_title"], "description": c["seo_desc"]}}})
    errs = (d.get("data") or {}).get("collectionUpdate", {}).get("userErrors") or []
    if errs or not d.get("data"):
        log("FAIL %s %s" % (handle, errs or json.dumps(d)[:160]))
    else:
        back = d["data"]["collectionUpdate"]["collection"]
        log("OK %-20s back=%dB seo=%r" % (handle, len(back["descriptionHtml"] or ""),
                                          (back["seo"] or {}).get("title")))
    time.sleep(0.3)
