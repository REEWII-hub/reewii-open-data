# -*- coding: utf-8 -*-
"""Batch 4: hand-written collection intros (29 collections), write + read-back verify."""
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
"christmas-stocking-holders": """Mantle hardware for stockings, plus the pieces that hold the garland. The hooks come in four- and six-packs, with bendable and 2-in-1 designs and foam padding where the metal meets the wood, sized for mantles from 0.87 to 4.1 inches thick. A weighted chrome snowflake version sits on the shelf instead of clamping, and a two-tier floor stand covers houses without a fireplace. Measure the mantle thickness before ordering - a clamp sized for a shelf edge will not close on a deep beam.""",

"canning": """Jars, lids and the kit that starts a pantry. Sizes run from 4-ounce minis in forty-packs to a one-gallon wide-mouth fermentation jar, with 12-, 16- and 32-ounce jars in regular and wide mouth. Lids are the consumable: split-type rings in boxes of thirty-six, one-piece stainless, acacia wood with silicone seals for dry goods, and 70mm leakproof caps. A boxed beginner kit bundles the tools and the rack. Match lid size to mouth - regular is 70mm, wide is 86mm, and the two never interchange.""",

"specialty-cookware": """The pieces that do one job well: butter warmers for seafood in singles and four-packs, microwave egg poachers, a ten-inch hybrid wok, mini cocottes and small melting pots. Capacities stay under a quart, which is the point - a sauce, a garnish or a single serving rather than a family meal. Most are induction ready and dishwasher safe, and the stainless is multi-ply rather than a single sheet. Check the base diameter against your smallest burner; a 0.23-quart warmer on a large gas ring will scorch.""",

"fondue": """Chocolate first: electric melting pots from 14 ounces up to a full fondue set with a sectioned tray, plus tea-light mugs that melt a single serving at the table. Forks come separately in twenty-four-piece sets, half wood handle and half stainless. Ceramic sets with four dipping bowls cover a cheese or butter course. An electric base holds a steady low heat, which is what keeps chocolate from seizing; a tea light works but needs watching. Capacity decides the crowd - 14 ounces serves about four.""",

"lids": """Replacement lids and covers, matched by container rather than by brand claim. The line covers 1-, 2-, 3- and 4-cup glass storage bowls, specific molds like 7202, 7210 and 7402, plus silicone stretch lids in fourteen sizes, microwave splatter covers in three diameters, and snap-on steam-vent lids. Buy by the model number printed on the bowl's base; a lid that looks right but comes from a different mold will seal unevenly. Stretch lids replace plastic wrap on bowls up to about eleven inches.""",

"steamers": """Steam in four formats: a stainless insert for a 6- or 8-quart pot, a folding basket with a heat-resistant handle, a three-quart standalone pot with lid, and microwave versions in glass and silicone. Bamboo adds a dim sum option with stackable tiers, and a turbo-steam canner set handles jars. The folding basket is the one that fits a pot you already own; the standalone is for households that steam weekly. Check the pot diameter before buying an insert - a 9-inch basket in an 8-inch pot will not seat.""",

"electric-kettles": """Electric kettles from 0.6 to 1.8 liters. The small end covers a 450ml travel kettle and a 1-liter model for a desk or a hotel room; the large end is a 1.7-liter double-wall kettle with cool-touch sides and auto shut-off. Temperature-control models carry five or six presets for green tea and pour-over, and a gooseneck version holds within a degree for coffee. Wattage runs 1200 to 1500, so a full boil takes about four minutes. Check the voltage before buying for travel - the 110V models are for US outlets.""",

"meat-grinders": """Slicers and grinders, from countertop to commercial. The slicers run 300 to 320 watts with 10- and 12-inch carbon steel blades and a removable carriage; a 1100-watt band saw handles bone-in cuts, and a manual 304 stainless grinder clamps to a table for small batches. A 350-watt four-in-one processor covers everyday grinding. Blade diameter decides what fits - a 12-inch slicer takes a whole ham, a 6.7-inch folds down for a home kitchen. Replacement blades are listed by model, so note the number before ordering one.""",

"lunch-boxes": """Two ways to keep food hot and one to keep it cold: cordless electric boxes with a 7200 to 9000mAh battery and a removable tray, plug-in heated boxes at 100 to 150 watts for a car or a desk, and insulated 9-liter cooler bags that hold twelve cans. Meal-prep container sets in twenty pieces cover the batch-cooking side. Capacity runs 0.9 to 1.8 liters, the lunch-for-one range. Check whether a box needs a wall outlet or a 12V car socket - the two are not interchangeable on the road.""",

"pots-pans": """Enameled cast iron, tri-ply stainless and ceramic nonstick, in the sizes a kitchen actually uses. Dutch ovens run 5.5 to 6 quarts with lids and are oven safe; fry pans come in 10 and 12 inches, with lids on the stainless, and a 2.6-quart skillet covers the daily egg-and-saute work. A 9x13 ceramic casserole and 8-ounce mini cocottes handle baking and single servings. Induction compatibility is marked per piece - cast iron and tri-ply work on any surface, thin aluminum does not.""",

"toaster-oven-cookware": """Parts and pans sized to a specific oven rather than a generic one. The line covers replacement racks, crumb trays and baking pans for 2-slice countertop ovens, French-door air fry ovens, and the SP101, SP151 and BOV800XL series, plus PTFE mesh baskets, reusable toaster bags and disposable roaster liners. Dimensions are printed per item because a pan that fits a 2-slice oven will not fit a French-door model. Measure the interior width and the rack spacing first, and note the model number from the door plate.""",

"tea-kettles": """Stovetop kettles, mostly whistling. Capacities run 2.1 to 3.7 quarts, in stainless, enamel and solid copper, with wood-pattern and cool-touch handles. A green floral enamel kettle is the vintage-leaning option; the 2.6-quart silver and 3.2-quart copper are the everyday ones. Whistles are loud on purpose. Check the base against your burner - enamel and copper want gas or a coil element, and an induction hob needs a magnetic base, which most of these do not have.""",

"griddles": """Flat cooking surfaces for the stove, the oven and the grill. Cast iron round griddles run 10.5 and 13.5 inches and double as a dosa tawa or a tortilla comal; a reversible 16-inch plate spans two burners; aluminum and stainless versions are lighter for daily use and dishwasher safe. Replacement griddles for GE gas ranges are listed by part number. Season cast iron before the first use and skip soap after; the nonstick and stainless versions are the ones for the dishwasher.""",

"cooktops": """Built-in and portable cooktops. Gas models run 30 and 36 inches with four or five burners up to 48,000 BTU, in stainless with cast iron grates. Electric and induction versions cover 12-, 24- and 30-inch cuts with two to five burners, in radiant ceramic glass or induction zones, and portable two-burner units at 1800 watts plug into a standard outlet. Cut-out dimensions matter more than nominal size - a 30-inch cooktop needs the exact opening in the counter, so measure the existing cut first.""",

"appliance-cooktops-ovens": """Countertop cooking appliances rather than built-ins: a 1600-watt pizza oven, a conveyor toaster rated at 450 slices an hour, 11-in-1 slow cooker roaster ovens at 6.5 quarts, heart-shaped waffle makers, 3-in-1 sandwich makers, a two-burner shawarma grill, and a 66-liter convection oven. Wattage and capacity are the two numbers to compare, and both are listed per item. Check the circuit before buying a commercial unit - the conveyor toaster and the shawarma grill want a dedicated 20-amp line.""",

"juicers": """Fruit presses and one masticating juicer. The presses run 0.44 gallons to 4.75 gallons, in stainless, beech and solid wood baskets, with two-barrel versions for a continuous batch and eight wooden blocks for stacking. A 370-watt electric tomato strainer handles sauce in volume, and a slow masticating juicer covers daily greens. Capacity is the deciding number: a 1.65-gallon press suits a few bottles of cider, a 4.75-gallon press suits a season of apples. Presses need to be screwed to a bench or held steady.""",

"iced-tea-machines": """Pitchers that brew cold, in 2- to 3-quart sizes. Glass and stainless bodies, a reusable filter basket, and a strength dial or selector that sets how long the tea steeps before it drops into the pitcher - the difference between a weak batch and a bitter one. One model doubles as an iced coffee and latte brewer, and all of them fit a fridge shelf at about ten inches of height with the lid on. The basket and lid are the parts that break, so check that replacements are listed.""",

"fall-wreaths": """Front-door wreaths from 18 to 28 inches, built from maple leaves, sunflowers, pumpkins, berries and eucalyptus in the cream-to-rust range that reads as autumn rather than Halloween. Sizes run 18, 22, 24, 26 and 28 inches, and the coverage difference is real: a 22-inch wreath sits inside a standard door panel, a 28-inch fills it. Most are artificial and rated for covered outdoor use, so a porch is fine and direct rain is not. Fluff the branches outward after unboxing and reshape again after a week.""",

"fall-bed-throws": """Throws in a weight that suits a sofa rather than a bed: 300GSM fleece, sherpa-backed fleece, cable knit, faux fur and a cotton quilt. Sizes run 50x60 and 50x70 for one seat, up to twin and queen for a bed. Colors lean to rust, sage, cream and rust-orange plaid, the palette that works from September through November. Sherpa and faux fur are the warmest and shed the most in a first wash; the cotton quilt is the one that goes in the dryer without worry.""",

"fall-front-door": """The porch layer, in the order it usually gets built: a wreath or a mat at eye level and foot level, garland along the frame, and something hanging from the porch roof. This collection carries the hanging half - 33- and 52-foot maple tinsel garlands, forty-seven-foot artificial leaf garlands, leaf swirls in packs of thirty-six, and ceiling kits for a covered porch. Tinsel tolerates weather; paper swirls belong indoors or under a roof. Measure the frame before ordering garland by the foot.""",

"christmas-pillows-throws": """Covers and one blanket, sized for a sofa rather than a bed. Pillow covers run 16x16, 18x18 and 20x20, in sets of two and four, with embroidered trees, snowmen and double-sided prints that let one cover serve two colour schemes. A blanket-pillow combines both for a reading chair. Inserts are not included on most covers, so measure the insert you own. Holiday prints date fast, which is why a two-pack works better than a four-pack in a small room.""",

"au-gratin-pans": """Oval ceramic dishes for a gratin, a casserole or a single serving. Sizes run from 8.6-ounce ramekins and 12-ounce singles up to a 40-ounce oval that serves two, in sets of two, four and six, plus a three-piece set with a deep lasagna pan. Handles are integral on most, which matters when the dish comes out of a hot oven. Ceramic holds heat and browns a crust better than glass; check that the piece is broiler safe before finishing it under the flame.""",

"fall-artificial-trees": """Small lighted trees for a table, a mantel or a porch corner: 24-inch tabletop maples in two-packs, 4- and 5-foot versions with 100 to 200 LEDs, and a black Halloween tree with orange and purple lights. Power is mostly battery, which frees the placement from an outlet, and some carry a timer. The 2-foot birch is the neutral option that still works after Thanksgiving. Bend the branches out on arrival - they ship compressed and the shape improves after a day.""",

"outdoor-doormats": """Coir and rubber-backed mats for a fall entry. Sizes run 17x30 and 17x60, plus 2x3 layering rugs in buffalo plaid for a double-mat look. Coir scrapes boots and takes weather, but sheds for the first week; the rubber backing keeps it from sliding on a painted porch. Printed greetings run from Happy Fall Y'all to Hello Pumpkin. Coir fades in direct sun over a season, so a covered entry keeps the print legible longer.""",

"fall-table-runners": """Table runners in lengths a real table needs: 13x36 and 13x48 for a small table, 13x60 and 13x72 for six to eight seats, and a 10-foot cheesecloth runner for a buffet or a long farm table. Materials run to jacquard, braided stripe, faux fur and 210GSM cotton, in rust, terracotta, burgundy and plaid. Measure the table and allow eight to twelve inches of drop at each end; a 72-inch runner on a 72-inch table reads as a row of placemats.""",

"tagines": """Conical cooking pots in clay, glazed ceramic and enameled cast iron. Sizes run 8 to 12 inches and 3.3 to 5.5 quarts, the range from a two-person tagine to a family one. Clay needs soaking and a diffuser on electric heat; cast iron goes from stovetop to oven and holds heat longer. The cone is functional - it returns condensation to the food instead of letting it escape. Check the base diameter against your burner and the weight against your shelf.""",

"ice-cream-machines": """Six machines, two scales. The home end covers a 1.5-quart freezer-bowl maker, a 2-quart attachment for a stand mixer, pint containers for prepping mix, and a 750-watt blender that churns as it blends. The commercial end is a 2000-watt hard-serve machine rated at 3.17 to 5.28 gallons an hour. Freezer-bowl models need the bowl frozen solid for 24 hours, so plan a batch a day ahead; compressor and commercial units churn on demand.""",

"combination-water-boilers-warmers": """Hot water at volume: 8-, 16-, 20- and 29-liter urns for a party or a church kitchen, with 50 to 196 cups of capacity and a dispensing faucet. Smaller units cover the counter - a 4-liter boiler and warmer with three dispensing modes, a 5.5-quart model with auto dispense and manual pump, and a thermo pot with four temperature presets and a slow-drip setting for coffee. Cups are the number to compare against the guest list; a 50-cup urn pours roughly 100 four-ounce servings.""",

"thanksgiving-decor": """The Thanksgiving table and the surfaces around it: velvet and foam pumpkins in singles and fourteen-piece mixes, wooden scarecrow door pieces, pumpkin string lights, and table runners in 210GSM cotton and faux fur, with place mats in sets of four. The palette is orange, cream and rust, which layers onto a fall table without competing with the china. Real pumpkins last about three weeks indoors; the velvet ones keep for seasons, so buy the real ones late.""",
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

print("planned:", len(plan), "| words min/max:", min(p["words"] for p in plan), max(p["words"] for p in plan))
io.open(OUT + r"\thin_collection_copy_plan4.json", "w", encoding="utf-8").write(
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
            ok += 1; print("  ok %-32s %d chars" % (p["handle"], len(dh)))
        else:
            err += 1; print("  VERIFY-FAIL", p["handle"], len(dh))
    print("written+verified:", ok, "errors:", err)
