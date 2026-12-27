# -*- coding: utf-8 -*-
"""Write custom.faq_json for the two collections that lack it."""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90); C.set_tunnel(HOST, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


FAQ = {
"automotive-lighting": [
 ("What voltage do these beacon lights run on?",
  "Most units accept 10 to 110 V, which is what lets one beacon run on a 12 V golf cart, a 24 V UTV or a 48 V forklift. Not every model spans the full range, so read the voltage line on the product page before ordering."),
 ("Are these lights rated for outdoor use?",
  "The IP rating on each listing answers that. IP68 is sealed against dust and continuous immersion, so it survives washdowns and an open trailer. IP65 handles rain but not a pressure wash. Match the rating to how the vehicle is cleaned and where it is parked."),
 ("Can I mount a strobe light without drilling?",
  "Yes. Magnetic-base beacons and the wireless strobe kits hold to a steel roof, hood or forklift mast, and lift off when the vehicle comes back inside. Grille and surface-mount lights do need a flat face or a drilled panel."),
 ("Which warning colour do I need?",
  "Amber is the standard for slow-moving and work vehicles - forklifts, tractors, UTVs, tow trucks - because it reads as caution rather than emergency. White and red are reserved for emergency or clearance use in most states. Switchable units cover both."),
 ("Do any of these kits fit RC cars?",
  "Some do. The wireless strobe sets with small lamp beads are sized for RC bodies, and the listing gives bead count and power source. Full-size beacons draw more current than an RC pack supplies, so keep the two groups separate."),
 ("Will a strobe drain the vehicle battery overnight?",
  "An LED strobe draws a few watts, far less than a halogen beacon, so a healthy battery recovers between shifts. Overnight drain usually traces back to a corroded fuse holder or a ground that stays live with the key off."),
],
"baking-sifters": [
 ("What does a baking sifter actually do?",
  "It breaks up lumps and adds air so flour, cocoa and powdered sugar measure and blend evenly. It earns its place in cakes, sponge and pastry, where a single lump leaves a streak in the crumb."),
 ("Do I need to sift flour for cookies?",
  "Not usually. Sifting helps when flour has sat in the bag for months, when the recipe asks for a fine crumb, or when cocoa and leavening have to be spread evenly through a dry mix."),
 ("Crank sifter or squeeze sifter - which one?",
  "A crank sifter holds more and works one-handed over a bowl, so it suits flour for a full batch. A squeeze or trigger sifter is for dusting a finished cake or lining a pan. The listing states capacity and mesh for each."),
 ("What mesh size should I pick?",
  "Fine mesh for powdered sugar and cocoa, medium for flour and dry mixes, coarse for bran and whole grains. Mesh count is listed per sifter, and a higher count gives a finer dust."),
 ("How do I clean a sifter without rusting the mesh?",
  "Tap out the dry powder first, then rinse in warm water and dry it fully before the mesh goes back in the drawer. Stainless models usually take the top rack of a dishwasher; check the listing before you assume."),
],
}

QID = """query($h:String!){ collectionByHandle(handle:$h){ id handle title } }"""
MUT = """mutation($mf:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$mf){ metafields{ key value } userErrors{ field message } } }"""

for handle, pairs in FAQ.items():
    d = gql(QID, {"h": handle})
    col = d["data"]["collectionByHandle"]
    if not col:
        print("MISSING", handle); continue
    val = json.dumps([{"q": q, "a": a} for q, a in pairs], ensure_ascii=False)
    if "--apply" not in sys.argv:
        print("%-24s would write %d bytes, %d items" % (handle, len(val), len(pairs)))
        continue
    d = gql(MUT, {"mf": [{"ownerId": col["id"], "namespace": "custom",
                          "key": "faq_json", "type": "json", "value": val}]})
    errs = (d.get("data") or {}).get("metafieldsSet", {}).get("userErrors") or []
    print("%-24s -> %s" % (handle, "OK" if not errs else errs))

if "--apply" in sys.argv:
    for handle in FAQ:
        d = gql("""query($h:String!){ collectionByHandle(handle:$h){
          metafield(namespace:"custom", key:"faq_json"){ value } } }""", {"h": handle})
        v = d["data"]["collectionByHandle"]["metafield"]
        print("readback %-24s %s" % (handle, (len(v["value"]) if v else "NONE")))
