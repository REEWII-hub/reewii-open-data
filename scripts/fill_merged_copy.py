# -*- coding: utf-8 -*-
"""Fill body copy + FAQ for the three collections that came out of the merge empty."""
import http.client, io, json, re, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=120)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:300])
    return d.get("data") or {}


CHECK = ["japandi-home-office-furniture", "holiday-gifts", "fall-dried-plants"]
for h in CHECK:
    c = gql("""query($h:String!){ collectionByHandle(handle:$h){ handle productsCount{count} } }""",
            {"h": h}).get("collectionByHandle")
    print("LINK TARGET %-36s %s" % (h, "%d items" % c["productsCount"]["count"] if c else "MISSING"))

PLAN = {
    "cleaning-supplies": dict(
        title="Cleaning Supplies & Paper Goods",
        html="""<p>This is the housekeeping shelf: trash bags in 4, 13 and 30 gallon sizes, paper towels from Bounty, Brawny, Sparkle, Viva and Scott, sponges, rubber gloves, microfiber cloths, surface spray and air freshener.</p>
<p>Two things decide most of these purchases. Bag size has to match the can, not the room - a 4 gallon liner in a 13 gallon kitchen bin slides down the sides, and a 30 gallon bag in a bathroom bin wastes a liner every day. Sheet count per roll matters more than roll count on paper towels, so compare the two numbers together before deciding which pack is cheaper per sheet.</p>
<ul>
<li>Trash bags: 4 gallon, 13 gallon, 30 gallon</li>
<li>Paper towels and paper goods</li>
<li>Sponges, scrubbers and microfiber cloths</li>
<li>Rubber gloves and cleaning mitts</li>
<li>Surface cleaner and air freshener</li>
</ul>""",
        faq=[("What size trash bag fits a standard kitchen bin?",
              "13 gallon fits most kitchen bins under 60 quarts. Measure the bin height and the rim width, then pick a bag a few inches taller than the bin so it folds over the rim instead of slipping in."),
             ("How many paper towel sheets are in a standard roll?",
              "A regular roll runs about 55 to 60 half sheets, and a double or mega roll runs 100 to 160. Multiply sheets by rolls to get the real total, because pack photos usually show only the roll count."),
             ("Are these cleaning supplies safe on glass and stainless steel?",
              "The microfiber cloths are, and they work with water alone. For spray cleaner, test on a hidden corner first: ammonia-based cleaners can dull stainless steel and cloud tinted glass over time."),
             ("Can I use 30 gallon bags for yard waste?",
              "They hold the volume but most municipal programs want paper yard bags. For leaves and clippings at home, a 30 gallon liner is fine as long as you keep the load light enough to lift."),
             ("Do rubber gloves come in different sizes?",
              "Yes - small, medium and large in most packs. Measure around the palm, not the fingers, since a glove that is tight across the palm tears at the thumb within a few uses.")]),
    "dried-flowers": dict(
        title="Dried Flowers & Preserved Stems",
        html="""<p>Dried and preserved stems that keep their shape without water: pampas grass, eucalyptus and lavender bunches, dried orange slices, cattail, bunny tails and mixed bundles in warm neutrals.</p>
<p>These are built for vases and wall arrangements where fresh flowers would drop within a week. Pampas and bunny tails shed, so a light spray of hairspray on the plume before arranging keeps the fluff off your table. Eucalyptus and lavender hold their scent for a few months and then fade to the shape alone. Keep everything out of direct sun - the colors bleach to beige faster than they dry out.</p>
<ul>
<li>Pampas grass and bunny tails</li>
<li>Eucalyptus and lavender bundles</li>
<li>Dried orange slices and seed pods</li>
<li>Mixed neutral bundles for tall vases</li>
</ul>
<p>For hanging height on a wall arrangement, see the <a href="https://reewii.com/pages/wall-art-hanging-height">wall hanging guide</a>.</p>""",
        faq=[("How long do dried flowers last?",
              "One to three years indoors if they stay out of direct sun and away from humidity. Pampas and eucalyptus hold shape longest; lavender drops its buds after a season and looks best replaced."),
             ("Do dried flowers need water?",
              "No - water ruins them. Keep the vase dry, or fill it with sand or paper so the stems stand upright without moisture wicking up and spotting the petals."),
             ("Why is my pampas shedding?",
              "Pampas always sheds a little. A light mist of hairspray over the plume, held a foot away, sets the fluff; then handle the stems by the base and keep them away from doorways and fans."),
             ("Can dried flowers go in a bathroom?",
              "Only with strong ventilation. Steam softens the stems and encourages mold in the seed heads, so a dry bedroom or living room is a better spot than a shower room."),
             ("How do I stop dried stems from tipping over?",
              "Use a vase heavy enough for the height, and fill the bottom third with sand or glass marbles. Tall pampas in a light ceramic vase will lean within a week otherwise.")]),
    "fall-dried-plants": dict(
        title="Fall Dried Plants",
        html="""<p>Dried stems in fall colors: wheat bundles, dried grasses, preserved eucalyptus in rust and amber, cattails, and mixed arrangements built around the oranges and browns of the season.</p>
<p>This is the shelf for a mantel or entry table that needs height without upkeep. The stems arrive already dried, so the only decision is vase proportion - a bundle should stand roughly one and a half times the height of its vase, which keeps a tall wheat bunch from looking top heavy on a low table. Keep them away from radiators; dry heat makes grasses brittle enough to snap at the tie.</p>
<ul>
<li>Wheat and dried grass bundles</li>
<li>Preserved eucalyptus in rust and amber</li>
<li>Cattails and seed stems</li>
<li>Mixed fall arrangements</li>
</ul>""",
        faq=[("What height vase suits a dried wheat bundle?",
              "About two thirds of the bundle height. Wheat at 30 inches sits well in a 20 inch vase; shorter and the arrangement looks top heavy, taller and the stems disappear inside."),
             ("Will dried fall stems hold up through Thanksgiving?",
              "Yes, and well past it. Dried grasses and wheat keep for a year or more indoors; the color fades gradually rather than dropping, so they can carry from fall into winter decor."),
             ("How do I keep dried grasses from breaking?",
              "Keep them off radiators and out of direct sun, and tie the bundle loosely so it can breathe. Dry indoor heat is what makes stems snap at the binding twine."),
             ("Can these go outside on a covered porch?",
              "Short term, yes; long term, no. Humidity and rain soften the stems and stain the tips, so a covered porch is fine for a party and a bad permanent home."),
             ("Do I need to trim the stems before arranging?",
              "Trim with sharp clippers at an angle so the bundle sits flat, and cut after you decide the vase - dried stems cannot be un-cut, and a bundle that is too short is the most common mistake.")]),
}


def main():
    for handle, spec in PLAN.items():
        c = gql("""query($h:String!){ collectionByHandle(handle:$h){ id handle title
          descriptionHtml seo{title description} } }""", {"h": handle}).get("collectionByHandle")
        if not c:
            print("%-22s MISSING" % handle); continue
        body = re.sub("<[^>]+>", " ", spec["html"])
        words = len(" ".join(body.split()).split())
        print("%-22s body_words=%d faq=%d" % (handle, words, len(spec["faq"])))
        if not APPLY:
            continue
        seo_desc = " ".join(body.split())[:150].rsplit(" ", 1)[0]
        d = gql("""mutation($input: CollectionInput!){ collectionUpdate(input:$input){
          collection{ handle } userErrors{ field message } } }""",
                {"input": {"id": c["id"], "descriptionHtml": spec["html"],
                           "seo": {"title": spec["title"] + " | ReeWii", "description": seo_desc}}})
        errs = ((d.get("data") or {}).get("collectionUpdate") or {}).get("userErrors") or []
        print("  body ->", "OK" if not errs else errs)
        faq = {"items": [{"q": q, "a": a} for q, a in spec["faq"]]}
        d = gql("""mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){
          metafields{ key } userErrors{ field message } } }""",
                {"mf": [{"ownerId": c["id"], "namespace": "custom", "key": "faq_json",
                         "type": "json", "value": json.dumps(faq, ensure_ascii=False)}]})
        errs = ((d.get("data") or {}).get("metafieldsSet") or {}).get("userErrors") or []
        print("  faq  ->", "OK" if not errs else errs)
        time.sleep(1)
        back = gql("""query($h:String!){ collectionByHandle(handle:$h){ descriptionHtml
          metafield(namespace:"custom", key:"faq_json"){ value } } }""", {"h": handle})["collectionByHandle"]
        txt = re.sub("<[^>]+>", " ", back["descriptionHtml"] or "")
        print("  readback: body=%d chars, faq=%d items"
              % (len(" ".join(txt.split())), len(json.loads(back["metafield"]["value"])["items"])))


if __name__ == "__main__":
    main()
