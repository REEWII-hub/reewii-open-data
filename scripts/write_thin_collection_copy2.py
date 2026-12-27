# -*- coding: utf-8 -*-
"""Batch 2: hand-written collection intros (13 collections), verified by read-back."""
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
"rolling-pins-baking-tools": """Rolling pins in four materials and three sizes. Marble models run 18.5 inches with stainless handles and four thickness rings, and come with a wooden cradle so the pin stays put on the counter. Straight and tapered wooden pins cover pastry, pizza and everyday cookie dough; the 7- and 9-inch minis are sized for a child's hands and for rolling small rounds. Nonstick and adjustable steel pins carry thickness rings for even dough height without a ruler. Marble stays cold, which is why it suits pie and croissant work; wood is lighter for volume baking.""",

"party-banners": """Ready-to-hang banners and door sets, organized by occasion rather than by material. There are milestone birthday backdrops, themed door sets for travel, retirement and appreciation weeks, seasonal glitter banners, and 90-foot papel picado strings that run the length of a room. Most pieces arrive pre-strung, which is the difference between a five-minute setup and a craft project. Check the hanging width before ordering: a door set covers one doorway, while a papel picado pack covers roughly ninety feet of wall.""",

"christmas-candleholders": """Two groups: centerpieces and small holders. The centerpieces are the 16- and 26-inch arrangements - three taper cups set in pine, roses or reindeer, built for a dining table or a mantel. The smaller pieces fill the rest of the house: iron taper holders, wooden tealight stands, four-inch candle rings that dress a plain pillar, and packs of vigil cups for a church or a long table. Check cup diameter against the candles you own - tapers run seven eighths of an inch, and a ring sized for a three-inch pillar will not fit a four-inch one.""",

"cookie-cutters-stamps": """Cookie molds and presses from several baking traditions: a wooden maamoul mold, a mooncake press, a concha cutter, a bunuelos rosette iron, an oreshki walnut form, plus four-piece cookie stamp sets with a beech handle for shortbread and sugar cookies. Wood molds are for dough that holds an impression - maamoul, springerle, speculoos. Metal presses are for softer dough that needs a clean release. Season a new wooden mold with a light oil and flour it before the first press, or the first batch will stick.""",

"christmas-tree-toppers": """Toppers in three families: bows, lighted pieces and holders. The velvet bows are the oversized ones, from a 20-inch statement to a 79-inch drape that spills down the tree. Lighted toppers include a 13.8-inch star and an app-controlled starburst with RGB settings. A twist-on stabilizer is sold separately for trees whose top branch cannot hold anything heavier than a star, and topper picks fill the gap between the topper and the first ornaments. Measure the top branch first: a 79-inch bow needs a full-size tree.""",

"snow-globes": """Musical and lighted snow globes, mostly tabletop size. Lantern styles run on a six-hour timer with a warm LED and swirling glitter; the rotating pieces play a tune while the scene turns - Santa over a village, a carousel, a snowman. The seasonal range is wider than Christmas: a Halloween witch book, a cowboy-boot cactus scene, a rose globe for a birthday or a remembrance gift. They run on batteries, so placement is not tied to an outlet. Check the height before buying for a shelf - the lanterns run six to nine inches tall.""",

"christmas-wreaths": """Front-door wreaths, plus the small ones that go everywhere else. Door sizes run 12 to 26 inches, in real-touch Norfolk pine, pre-lit Crestwood spruce, and a pre-lit wintry pine with app-controlled RGB lights and a built-in timer. The cabinet line is the practical half: six- and four-packs of mini wreaths for kitchen cabinets, and candle rings for pillars. Measure the door before ordering a 26-inch wreath - at that size the wreath covers the hardware and most of the upper panel, which is the look, but not on a narrow door.""",

"gift-wrap-storage": """Wrapping paper storage that ends the tube pile. Options split into over-the-door bags, one of which hangs 63 inches and holds gift bags as well as rolls; a 40-inch zip bag sized for eighteen rolls; slim vertical organizers for a closet corner; and rolling carts for households that wrap in the middle of the room. Twelve roll holders are sold loose for a drawer or a shelf. Measure the longest roll you buy - most run 30 to 40 inches, and a 40-inch bag will not take a 48-inch roll.""",

"holiday-light-storage": """The hardware and storage side of holiday lighting: reels and holders that keep a strand from tangling between seasons, clips for gutters, shingles and permanent outdoor lights, suction cups for glass, C9 bulb caps that stop a dead bulb from glowing, and cord organizers for extension runs. This is the category that saves a second order in December, when one missing clip stops a whole roof line. Buy clips by strand count rather than by box: a 100-light run along a gutter needs roughly one every 12 inches.""",

"fall-throw-pillow-covers": """Covers only, so the inserts you already own do the work. Sizes run from a 12x20 lumbar through 18x18, 20x20 and 22x22 up to the 26-inch euro squares, in velvet, chenille, boucle and faux leather, with the fall palette carried by brown plaid, rust and neutral checks. Most are two-packs, which is the right count for a sofa that needs symmetry. Measure the insert rather than the old cover: a 22-inch insert in a 20-inch cover gives a full, tight look, and the reverse leaves the corners empty.""",

"artificial-trees": """Faux trees with two purposes: holiday and year-round. The holiday side covers pre-lit pencil trees with app control, 4-foot solar trees for a porch or yard, and lighted birch for an entry. The year-round side runs olive, eucalyptus and banyan from 5 to 8 feet, with natural-look trunks, silk leaves and a slim profile that fits a corner. Everything assembles into a stand in a few minutes, which is the reason to buy faux for a hallway or a rental. Check the height against the ceiling and the planter width against the floor space.""",

"christmas-ball-ornaments": """Sets by count and finish. The 100-count and 30-count boxes cover a full tree in one colour story - copper, black and champagne gold, or a shatterproof velvet finish for a house with pets and small children. Larger singles run to six-inch balls for a doorway or the lower branches of a big tree, and twelve-piece picks fill the gaps where a ball will not hang. Hand-blown glass is the fragile, reflective option and needs its own storage box. Buy by tree height: a seven-foot tree takes about 100 ornaments before it looks finished.""",

"photobooth-props": """Photo-booth pieces for the wall and for the hands: 24-design prop sets on double-sided PVC, a hundred-pack of prop money, oversized foam-board head cutouts, foil fringe curtains for a backdrop, and custom printed backdrops in several sizes, including memorial and Halloween themes. The custom backdrops are the part to order ahead, since the print is made to order. Hang the fringe on a tension rod or tape a strip to the wall; one curtain covers about three feet, so a six-foot wall takes two.""",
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
io.open(OUT + r"\thin_collection_copy_plan2.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))

if APPLY:
    MU = """mutation($input:CollectionInput!){
      collectionUpdate(input:$input){ collection{ id handle } userErrors{field message} } }"""
    ok = err = 0
    QV = "query($id:ID!){ collection(id:$id){ handle descriptionHtml } }"
    for p in plan:
        r = gql(MU, {"input": {"id": p["id"], "descriptionHtml": p["descriptionHtml"]}})
        bad = ("errors" in r) or (r.get("data", {}).get("collectionUpdate", {}).get("userErrors"))
        if bad:
            err += 1; print("  FAIL", p["handle"], json.dumps(r)[:160]); continue
        v = gql(QV, {"id": p["id"]})
        dh = v["data"]["collection"]["descriptionHtml"] or ""
        if len(dh) > 400 and dh[3:40] == p["descriptionHtml"][3:40]:
            ok += 1; print("  ok", p["handle"], len(dh), "chars")
        else:
            err += 1; print("  VERIFY-FAIL", p["handle"], len(dh))
    print("written+verified:", ok, "errors:", err)
