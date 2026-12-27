# -*- coding: utf-8 -*-
"""Batch 3: hand-written collection intros (9 collections), write + read-back verify."""
import http.client, io, json, ssl, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
APPLY = "--apply" in sys.argv

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


COPY = {
"headwear": """Party headwear by occasion: birthday crown and sash sets in gold, rose gold and black for a specific age, clown hats and witch hats for costumes, and mini party hats sold by the ten-pack for stuffed animals, dolls and place settings. Sizes are mostly one-size adult with an elastic or ribbon tie, alongside kids' witch hats and small tiaras. The crown-and-sash sets are the gift version, arriving with the pin included, which is what makes them read as a present rather than a prop. Check the age number printed on the crown before ordering - these are numbered, not adjustable.""",

"backgrounds": """Backdrops and fringe curtains. The curtains are the fast layer: foil fringe in silver, red, black and gold, sold in four- and five-packs, with each panel covering about three feet of wall. The printed backdrops are the slow layer - age-specific birthday designs, seasonal and memorial themes, and a custom size up to 10x6 feet printed to order. Hang curtains on a tension rod or tape them up, and steam the folded creases out before the event, because foil holds a fold. Order custom prints about two weeks ahead.""",

"pastry-tools-beaters": """Hand beaters and mixer attachments. The hand tools cover a cordless two-in-one mixer, a semi-automatic rotary whisk driven by pushing the handle, a 12-inch rotary beater, and mini silicone whisks for small batches. The attachments are the replacement side: flat beaters for 3.5-, 4.5- and 5-quart tilt-head stand mixers, a 30-quart commercial beater, plus nylon and left-handed versions. Match the attachment to the bowl size and model number rather than to the brand name alone - a 4.5-quart beater will not seat in a 6-quart bowl-lift mixer.""",

"pendants-drops-finials": """Glass-blown and handcrafted ornaments, mostly celestial. The range runs from a radiant star and a jeweled sun to a crescent moon and a full set of planets, alongside a ceramic blank for sublimation printing and a voice-recording piece. Glass ornaments are mouth-blown, so wall thickness and the paint line vary slightly between units - that is the difference from molded plastic. Store them in a divided box with the original tissue, and keep a loaded branch from carrying too many: the metal cap is the only attachment point.""",

"bells-sleigh-bells": """Bells in three roles: tree ornaments, door bells and party favors. The ornament line covers steel sleigh bells on a satin ribbon, gold plastic bell pendants by the dozen, jingle bells, a pierced silver-plated annual-edition bell, and a light-up bell with a warm LED. The favor line is the bulk side: thirty-packs of small silver bells and twenty-four-piece whistle-and-ticket sets for a Polar Express table. Steel sleigh bells ring with a grain; plastic bells ring flat, so buy steel if the sound is the point.""",

"figurine-ornaments": """Small figures that hang or sit: felted mice, a moon with crescent legs, an astronaut, a light-up miniature holiday scene, and a voice-recording ornament shaped like a tree in a bottle. Materials split into glass-blown, felted wool and painted resin, and the glass pieces are the ones that need a divided box between seasons. Sizes stay under four inches, so they suit a small tree or a tabletop display. The recording piece takes a message at the press of a button, which is the one people buy as a keepsake.""",

"kettles-tea-machines": """Kettles and cold-brew gear. Electric kettles run 1.7 liters with auto shut-off, plus a temperature-control model with five presets for green tea and pour-over. The iced tea makers are the other half: two- to three-quart glass pitchers with a reusable filter basket and a brew-strength dial, in plastic, glass and stainless bodies. A mug warmer and a handheld milk frother cover the desk and latte side. Check fridge clearance before ordering a three-quart pitcher - with the lid on it needs about eleven inches of shelf height.""",

"christmas-swags": """Teardrop swags for the places a wreath will not hang: the top of a mirror, a cabinet door, a balcony rail, a stair rail. Sizes run 28 to 36 inches, singly and in two-packs, in real-touch Norfolk pine with a bow, in pre-lit versions with a timer, and in a smaller mirror swag. The cabinet line is a four-pack of mini swags for kitchen doors. Measure the drop first - a 36-inch teardrop on a standard cabinet door covers the handle, which is fine on a pantry and wrong on a door you open every day.""",

"appliance-mixers-grinders": """Stand mixers and the attachments that make them earn the counter space. Mixers run from a 4.5-quart tilt-head to a 5-quart artisan model, in onyx black and almond cream. The attachment line covers flex-edge beaters for 4.5-, 5- and 6-quart bowls, a food grinder for meat and vegetables, and a slicer-shredder set. Bowl size and lift type decide compatibility - a beater made for a tilt-head bowl will not seat in a bowl-lift machine, so check the model number before ordering a replacement.""",
}

plan = []
for h, body in COPY.items():
    r = gql("""query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml
      productsCount{count} } }""", {"h": h})
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISSING", h); continue
    plan.append({"handle": h, "id": c["id"], "title": c["title"], "n": c["productsCount"]["count"],
                 "existing_len": len(c["descriptionHtml"] or ""), "words": len(body.split()),
                 "descriptionHtml": "<p>%s</p>" % body})

print("planned:", len(plan), "| words:", [p["words"] for p in plan])
io.open(OUT + r"\thin_collection_copy_plan3.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))

if APPLY:
    MU = """mutation($input:CollectionInput!){
      collectionUpdate(input:$input){ collection{ id handle } userErrors{field message} } }"""
    QV = "query($id:ID!){ collection(id:$id){ handle descriptionHtml } }"
    ok = err = 0
    for p in plan:
        r = gql(MU, {"input": {"id": p["id"], "descriptionHtml": p["descriptionHtml"]}})
        if ("errors" in r) or r.get("data", {}).get("collectionUpdate", {}).get("userErrors"):
            err += 1; print("  FAIL", p["handle"], json.dumps(r)[:160]); continue
        v = gql(QV, {"id": p["id"]})
        dh = v["data"]["collection"]["descriptionHtml"] or ""
        if len(dh) > 400 and dh[3:40] == p["descriptionHtml"][3:40]:
            ok += 1; print("  ok", p["handle"], len(dh), "chars")
        else:
            err += 1; print("  VERIFY-FAIL", p["handle"], len(dh))
    print("written+verified:", ok, "errors:", err)
