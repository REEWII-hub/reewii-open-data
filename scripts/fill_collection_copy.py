# -*- coding: utf-8 -*-
"""Write real descriptions + SEO fields for the empty top-level collections.

Copy is grounded in each collection's actual product mix (dist/big-collection-samples.json):
concrete specs that appear on the listings, no prices, no invented claims, ASCII only.

  python fill_collection_copy.py --dry
  python fill_collection_copy.py --apply
"""
import http.client, io, json, os, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "collection-copy-plan.json")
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
PATH = "/admin/api/%s/graphql.json" % API


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


def log(m):
    line = "%s %s" % (time.strftime("%H:%M:%S"), m)
    print(line, flush=True)
    with io.open(LOG, "a", encoding="utf-8") as f:
        f.write(line + "\n")


COPY = {}

COPY["bath"] = {
"seo_title": "Bathroom Vanities, Sinks & Towel Racks | ReeWii",
"seo_desc": "Bathroom vanities, ceramic vessel sinks, mirror medicine cabinets, and heated towel racks - vanity depths and clearance numbers listed on every item.",
"html": """<p>Bath collects the fixtures and fittings that decide whether a bathroom works before it decides whether it looks good: bathroom vanities in wall-mounted and freestanding builds, ceramic vessel and undermount sinks, mirror medicine cabinets with adjustable interior shelves, electric heated towel racks, and the towel bars, hooks, and shelving that fill out the rest of the room.</p>
<p>Vanity width and the clear floor space in front of it are the two numbers behind most returns. A 24 in vanity fits a narrow half bath, 30 to 36 in covers a standard single sink, and 48 in and up is where double sinks start. Check the door swing and the finished floor height before ordering. The <a href="https://reewii.com/pages/bathroom-vanity-clearance">bathroom vanity clearance guide</a> has the dimensional rules, and the <a href="https://reewii.com/pages/open-data">open dataset</a> holds the underlying tables if you are working from your own drawing.</p>
<ul>
<li>Wall-mounted, floating, and freestanding vanities with ceramic or resin sinks</li>
<li>Mirror medicine cabinets with adjustable shelves and soft-close doors</li>
<li>Electric heated towel racks, towel bars, and over-door hooks</li>
<li>Shower doors, over-toilet cabinets, and narrow storage towers</li>
</ul>
<p>Each listing states its own width, depth, and finish. Measure the alcove, the plumbing rough-in, and the door swing against those numbers rather than against the room's nominal size.</p>""",
}

COPY["cookware"] = {
"seo_title": "Cast Iron, Nonstick & Enameled Cookware | ReeWii",
"seo_desc": "Enameled cast iron Dutch ovens, skillets, nonstick sets, and kettles - base diameter, induction compatibility, and oven-safe limits listed per piece.",
"html": """<p>Cookware covers the pieces a working kitchen actually reaches for: enameled cast iron Dutch ovens, pre-seasoned skillets, hybrid nonstick woks, ceramic nonstick sets, stovetop tea kettles, and the smaller pans and racks cut for a toaster oven.</p>
<p>Two specs matter more than the copy on the box. First, base diameter against your burner: a 12 in skillet on a 6 in burner heats unevenly, and an 8 in pan wastes a 12 in burner. Second, whether the piece is induction-ready, because a non-magnetic base simply will not heat on induction. Both are listed per item, along with oven-safe temperature and whether the coating is PFAS-free.</p>
<ul>
<li>Enameled cast iron Dutch ovens and braisers with lids</li>
<li>Cast iron skillets and dual-handle pans, pre-seasoned</li>
<li>Nonstick and ceramic cookware sets, induction-ready</li>
<li>Stovetop kettles, woks, and toaster oven cookware</li>
</ul>
<p>If you are laying out the kitchen around these, the <a href="https://reewii.com/pages/kitchen-island-aisle-width">kitchen island and aisle width guide</a> covers the clearances, and every table is in the <a href="https://reewii.com/pages/open-data">open dataset</a>.</p>""",
}

COPY["holiday-gifts"] = {
"seo_title": "Wreath Hangers, Ornaments & Advent Calendars | ReeWii",
"seo_desc": "Front-door wreath hangers, Christmas ornaments, and advent calendars - load ratings, adjustable spans, and door clearance listed on every item.",
"html": """<p>Holiday and Gifts is the December shelf: front-door wreath hangers, Christmas tree ornaments, advent calendars, and the small decorative pieces that carry a season without a full redecorate.</p>
<p>Wreath hangers are the practical core here and the easiest thing to get wrong. An over-the-door hook has to clear the door thickness and the weatherstripping, an adjustable hanger spans a fixed range such as 15.5 to 26 in, and a suction version needs a clean, non-porous surface to hold a loaded wreath. Load ratings differ widely between an 8 lb wire hook and a 60 lb rated bracket, so match the hook to the wreath you own rather than to the door.</p>
<ul>
<li>Over-the-door, adjustable, and suction-cup wreath hangers</li>
<li>Personalized initial ornaments and tree ornaments</li>
<li>Advent calendars and countdown gift sets</li>
<li>Small front-door and mantel decor pieces</li>
</ul>
<p>Putting it all away is its own fitting problem - read the <a href="https://reewii.com/pages/closet-depth-sizes">closet depth guide</a> before buying bins for a shelf that is shallower than you think.</p>""",
}

COPY["seasonal-decor"] = {
"seo_title": "Seasonal Decor: Wreaths, Ornaments & Door Decor | ReeWii",
"seo_desc": "Wreaths, wreath hangers, ornaments, and countdown calendars for the front door and the tree - dimensions and load ratings listed per piece.",
"html": """<p>Seasonal Decor is the rotating layer of the house: wreaths and wreath hangers for the front door, ornaments and countdown calendars for the tree, and the accent pieces that change with the calendar rather than with the furniture.</p>
<p>Treat it as a fitting problem first. Door decor has to clear the gap between door and frame, hold its rated load when wet, and survive wind on an exposed entry. Indoors, garlands and ornaments are limited by the branch spacing of the tree and by what the stand can carry. Every listing states its own dimensions, material, and load rating, so measure the door, the frame gap, and the tree before ordering.</p>
<ul>
<li>Front-door wreath hangers in metal, clear, and suction styles</li>
<li>Christmas ornaments, initial ornaments, and advent calendars</li>
<li>Mantel, wall, and tabletop seasonal accents</li>
</ul>
<p>Most of this comes out for six weeks and goes back into a box, so the <a href="https://reewii.com/pages/closet-depth-sizes">closet depth guide</a> is worth a read before the storage run.</p>""",
}

COPY["kitchen-dining"] = {
"seo_title": "Meat Grinders, Mixer Parts & Cookware | ReeWii",
"seo_desc": "Meat grinders, stand mixer bowls and covers, cast iron cookware, flatware, and bottling supplies - fit notes and dimensions listed for every item.",
"html": """<p>Kitchen and Dining covers the prep and serving layer: meat grinders, stand mixer accessories, cast iron and nonstick cookware, flatware sets, fermentation and bottling supplies, and the kettles and pans that live on the counter every day.</p>
<p>Fit is stated per item, and it is the part people skip. A bowl liner or pouring chute is cut for a specific mixer head - 5 qt tilt-head and 6 qt bowl-lift are not interchangeable - and a fitted cover is cut to one machine's footprint, not to an average stand mixer. Flatware counts, pan diameters, and bottle capacities are listed against the item too, so compare them with the drawer, the cabinet, and the machine you already own.</p>
<ul>
<li>Meat grinders and sausage making equipment</li>
<li>Stand mixer bowls, liners, chutes, and fitted covers</li>
<li>Cast iron, carbon steel, and nonstick cookware</li>
<li>Flatware sets, kettles, fermentation and bottling supplies</li>
</ul>
<p>Counter and aisle planning numbers are in the <a href="https://reewii.com/pages/kitchen-island-aisle-width">kitchen island and aisle width guide</a>; the full table set is in the <a href="https://reewii.com/pages/open-data">open dataset</a>.</p>""",
}

COPY["appliances"] = {
"seo_title": "Stand Mixer Parts, Liners & Espresso Tools | ReeWii",
"seo_desc": "Stand mixer bowls, liners, chutes and covers, parchment and air fryer liners, espresso knock boxes, and toaster oven racks - model fit listed per item.",
"html": """<p>Appliances here means the parts and consumables that keep a countertop machine useful: stand mixer bowls, liners, pouring chutes and fitted covers, parchment and air fryer liners, espresso knock boxes and tampers, toaster oven racks, and ice cream maker accessories.</p>
<p>Compatibility is the whole game, and it is model-specific rather than brand-wide. A tilt-head 5 qt liner does not fit a bowl-lift 6 qt head, a cover sized 14.4 x 18 x 10 in matches one machine and hangs loose on another, and a replacement rack is cut for a named toaster oven model. Each listing names the machine it fits along with its own dimensions, so read the model number on the plate under your appliance before ordering.</p>
<ul>
<li>Stand mixer bowls, bowl liners, pouring chutes, and covers</li>
<li>Parchment sheets, air fryer liners, and toaster oven racks</li>
<li>Espresso knock boxes, tampers, and coffee accessories</li>
<li>Ice cream maker and food processor accessories</li>
</ul>
<p>If you are planning where these live, counter depth and clearance numbers are in the <a href="https://reewii.com/pages/kitchen-island-aisle-width">kitchen island and aisle width guide</a>.</p>""",
}

COPY["automotive-lighting"] = {
"seo_title": "LED Strobe & Beacon Lights for Forklifts, ATV | ReeWii",
"seo_desc": "LED strobe and beacon lights for forklifts, ATVs, UTVs, and golf carts - voltage range, mount type, and IP rating listed on every unit.",
"html": """<p>Automotive Lighting is warning and work lighting for vehicles that are not cars: LED strobe and beacon lights for forklifts, ATVs, UTVs, tractors, golf carts, and RC builds, plus grille and surface-mount hazard lights.</p>
<p>Three specs decide whether a light is legal and useful where you drive it. Voltage range: many units run 10 to 110 V, which is what lets the same beacon work on a 12 V cart and a 48 V forklift. Mount type: magnetic bases move between vehicles, surface-mount needs a drilled panel, and grille lights need a flat face to sit against. And ingress rating, where IP68 is the number that survives washdowns and weather. Flash pattern count and color - amber, white, or switchable - are listed per unit, because a steady amber and a multi-pattern strobe are used for different jobs.</p>
<ul>
<li>LED beacon and strobe lights, 10-110 V, magnetic and fixed mount</li>
<li>Grille and surface-mount hazard lights, IP68</li>
<li>Wireless strobe sets with remote controllers</li>
<li>Replacement automotive LED bulbs</li>
</ul>""",
}

MUT = """mutation($input: CollectionInput!){
  collectionUpdate(input:$input){
    collection{ id handle descriptionHtml seo{ title description } }
    userErrors{ field message }
  }
}"""

QID = """query($h:String!){ collectionByHandle(handle:$h){ id handle title descriptionHtml seo{title description} } }"""


def main():
    plan = []
    for handle, c in COPY.items():
        d = gql(QID, {"h": handle})
        col = d["data"]["collectionByHandle"]
        if not col:
            log("MISSING %s" % handle); continue
        plan.append({"handle": handle, "id": col["id"],
                     "old_chars": len(col["descriptionHtml"] or ""),
                     "seo_title": c["seo_title"], "seo_desc": c["seo_desc"],
                     "html": c["html"],
                     "html_words": len(c["html"].split())})
    json.dump(plan, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for p in plan:
        log("PLAN %-22s id=%s old=%dB new=%d words, seo_title=%d chars, seo_desc=%d chars"
            % (p["handle"], p["id"].split("/")[-1], p["old_chars"], p["html_words"],
               len(p["seo_title"]), len(p["seo_desc"])))

    if "--apply" not in sys.argv:
        log("dry run; add --apply to write")
        return

    for p in plan:
        payload = {"id": p["id"], "descriptionHtml": p["html"],
                   "seo": {"title": p["seo_title"], "description": p["seo_desc"]}}
        d = gql(MUT, {"input": payload})
        errs = (d.get("data") or {}).get("collectionUpdate", {}).get("userErrors") or []
        if not d.get("data"):
            log("FAIL %s raw=%s" % (p["handle"], json.dumps(d)[:200]))
            continue
        if errs:
            log("FAIL %s %s" % (p["handle"], errs))
        else:
            c = d["data"]["collectionUpdate"]["collection"]
            log("OK %-22s back: desc=%dB seo_title=%r" % (
                p["handle"], len(c["descriptionHtml"] or ""), (c["seo"] or {}).get("title")))
        time.sleep(0.3)


if __name__ == "__main__":
    main()
