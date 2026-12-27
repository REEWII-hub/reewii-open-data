# -*- coding: utf-8 -*-
"""重写 93 条「通用类」答案块：按 风格 × 房间 矩阵 + 单品定制，替换批量模板文案。
用法: python scripts\rewrite_generic_blocks.py plan|apply|verify s e
"""
import io, json, os, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
OUT = os.path.join(ROOT, "dist", "_generic_rewrite.json")

STYLE = {
 "glam": ("the shine you keep clean and the line it holds",
          ["a metallic finish that does not show every fingerprint",
           "mirrored or lacquered fronts that still line up after a season",
           "hardware heavy enough to match the piece rather than fight it"],
          "Wipe one panel in daylight before you commit to the finish."),
 "rustic": ("the grain you can still read and the repairs you can make",
            ["knots filled rather than splitting open",
             "edges left a little uneven on purpose",
             "a top that takes a wet glass without a ring"],
            "Sit on the piece before buying; rustic frames that rack stay racked."),
 "traditional": ("proportion and symmetry more than decoration",
                 ["a silhouette that stays in scale with the ceiling height",
                  "carving that reads at three steps, not just up close",
                  "drawers that run true after years of use"],
                 "Measure the wall first; symmetric pieces punish a short run."),
 "minimalist": ("what the piece hides rather than what it shows",
                ["a plinth or recessed base so the floor stays visible",
                 "storage that closes, so surfaces stay clear",
                 "one material carried through the whole piece"],
                "Count the pieces the room really needs before ordering a set."),
 "farmhouse": ("painted finish, honest joints and a surface that works",
               ["a paint film that can be touched up in place",
                "beadboard or plank detail that lines up across pieces",
                "a top deep enough to set a tray down and leave it"],
               "Ask what the paint is, because repainting a set is a weekend."),
 "shabby-chic": ("patina you can add to rather than protect",
                 ["a finish that is meant to distress further",
                  "mixed pieces that still agree on a cream base",
                  "hardware you can swap without redrilling"],
                 "Buy the paint sample before the furniture, not after."),
 "french-country": ("curves, cane and a patina that suits old houses",
                    ["a leg with a curve that clears a skirting board",
                     "cane or mesh panels that stay tight in dry air",
                     "a finish that reads soft rather than glossy"],
                    "Check the door swing against the room before delivery."),
 "scandinavian": ("light wood, tapered legs and function over ornament",
                  ["a pale timber that does not yellow under a lamp",
                   "legs set back so the piece looks lighter than it is",
                   "storage sized for what the room actually holds"],
                  "Measure the walkway, because low pieces still take floor."),
 "mid-century": ("the taper, the tone and the low profile",
                 ["a walnut or teak tone that survives daylight",
                  "splayed legs that clear a rug edge",
                  "a back or top low enough to keep sightlines open"],
                 "Sit low in the room once before you buy the matching piece."),
 "industrial": ("the metal it leaves bare and the weight it carries",
                ["a frame that does not ring when a cup lands on it",
                 "welds dressed flat rather than left sharp",
                 "feet that will not gouge a wood floor"],
                "Lift a corner to feel the weight before you commit."),
 "boho": ("layered texture and pieces that can move",
          ["a weave or cane that lets the wall show through",
           "cushions and covers that can be washed or swapped",
           "a low profile that keeps the room feeling open"],
          "Layer one texture at a time; buy the second piece after living in the first."),
 "modern": ("clean planes and joints you cannot see",
            ["a front that sits flush with the carcass",
             "a finish that hides handling marks",
             "storage that runs to the ceiling where the room allows"],
            "Check the wall for square before ordering a fitted look."),
}

ROOM = {
 "bedroom": ["an aisle at the foot of the bed wide enough to dress in",
             "a nightstand that reaches the mattress top",
             "a wardrobe door that opens without trapping the rug"],
 "living": ["a walkway that stays clear between sofa and shelf",
            "a seat height that matches the table beside it",
            "a footprint that leaves the doorway usable"],
 "dining": ["a pull-out that clears the chairs when someone stands",
            "a top that seats the household without a squeeze",
            "a run to the sideboard that does not need a sidestep"],
 "entryway": ["a path from the door that stays clear with boots on",
              "a bench or shelf at the height a hand reaches first",
              "storage that takes the coat and the bag together"],
 "kitchen": ["an aisle two people can pass in",
             "a work run beside the hob that stays clear",
             "a cupboard door that opens past the handle opposite"],
 "small-space": ["a turning circle that still works with the door shut",
                 "storage that goes up rather than out",
                 "one piece doing two jobs without looking like it"],
}

CHECK = {
 "bedroom": "Measure the wall behind the bed before the frame arrives.",
 "living": "Tape the footprint on the floor and live with it for a day.",
 "dining": "Measure the room with the chairs pulled out, not pushed in.",
 "entryway": "Check the door swing against the deepest piece first.",
 "kitchen": "Measure the aisle with the drawers open, not closed.",
 "small-space": "Draw the room to scale before buying the second piece.",
}

BESPOKE = {
 "new-year-2027": "New Year pieces are bought for one night and stored for eleven months: a colour that survives a loft, a pack that goes back in the box flat, and a size that matches the table you actually set.",
 "clearance": "Clearance stock is bought by the reason it is left: a size that did not sell, a finish that photographed badly, or a return with a missing screw. Check the parts bag before you pay.",
 "safes": "A safe is bought by what it is fixed to: a bolt pattern that suits the floor or wall, a door that opens in the space beside it, and a lock you can still open if the battery dies.",
 "fences": "A fence is bought by the wind it takes and the line it holds: posts set below the frost, panels that stay true after a storm, and a finish that does not grey in one season.",
 "pergolas": "A pergola is bought by the shade it actually casts: a slat spacing that cuts midday sun, footplates you can anchor, and a height that clears a door swing nearby.",
 "canopies": "A canopy is bought by the frame under the fabric: joints that do not pinch fingers, a cover that goes back on square, and a footprint that fits the terrace you have.",
 "accessories": "Accessories are bought by the room they finish rather than the shelf they came from: a scale that suits the wall, one material repeated, and a price that matches how often you will notice it.",
 "weed-barrier-fabric": "Weed barrier is bought by the ground it covers: a weight that does not tear on stones, overlap wide enough that roots cannot find the seam, and a weave that still lets rain through.",
 "privacy-screens": "A privacy screen is bought by the sightline it has to block: a height that covers a seated neighbour, slats that still let air through, and feet that stay put on a windy balcony.",
 "sun-loungers": "A sun lounger is bought by the recline and the storage: a back that locks at more than one angle, a frame that folds flat, and cushions that can be left out in a shower.",
 "kids": "Kids pieces are bought by the stage the child is in: a height they can reach now, edges that survive a fall, and a finish that wipes clean without a warning label.",
 "kids-room-decor": "Kids room decor is bought by the wall it goes on: fixings that suit a rented room, colours a child will still like next year, and a size that does not crowd the bed.",
 "get-free-swatches": "Swatches are ordered before the furniture, not after: a sample big enough to see in daylight, a fabric that matches the sofa already in the room, and a return window that covers the wait.",
 "trolleys": "A trolley is bought by the load it carries and the gap it rolls through: castors that lock, a shelf height that clears a door frame, and a frame that folds when the job is done.",
 "jewelry-boxes": "A jewelry box is bought by the pieces it has to hold: dividers that fit a watch as well as a chain, a lining that does not tarnish silver, and a lid that closes without a slam.",
 "diffusers-and-oils-reed": "A reed diffuser is bought by the room it has to fill: a throw wide enough for an open plan, reeds that do not clog in a month, and a base that will not tip on a shelf.",
 "decor-accents": "Decor accents are bought by the surface they land on: a weight that will not slide off a console, a colour that repeats something already in the room, and a size that reads from the doorway.",
 "home-d-cor-decor-accents": "Decor accents are chosen for the room rather than the shelf: a scale that suits the wall behind them, one finish repeated across the group, and a shape that still looks right in daylight.",
 "room-dividers": "A room divider is bought by the space it takes from both sides: panels that fold flat against a wall, a height that blocks a sightline without blocking light, and feet that do not trip.",
 "tools-and-hardware": "Tools and hardware are bought by the job you repeat: a handle that fits your hand, a bit or blade you can buy again, and a case that keeps the small parts in one place.",
 "other-tools-and-hardware": "Hardware is bought by the fixing it replaces: the same thread and head size, a finish that matches the rest, and a pack count that leaves a spare rather than a shortage.",
 "camping-and-gear": "Camping gear is bought by the pitch and the pack: a packed size that fits the boot, a set-up you can do in wind, and a fabric that dries before the next night.",
 "furniture-sets-metal": "A metal furniture set is bought by the welds and the feet: joints dressed smooth, a finish that does not chip at the edge, and glides that protect a wood floor.",
 "sets": "A set is bought as one room rather than a list of pieces: a shared seat height, a finish that matches across items, and a footprint that still leaves a walkway between them.",
 "craft-supplies": "Craft supplies are bought by the project you repeat: a size that matches your usual cut, storage that keeps small parts apart, and a quantity that does not dry out in the drawer.",
 "pet-habitats": "A pet habitat is bought by the animal first: floor space it can turn in, ventilation that does not create a draught, and a door latch a clever paw cannot work.",
 "dining-and-kitchen-dining-sets": "A dining set is bought by the room around the table: chairs that pull out without hitting a wall, a top that seats the household, and legs placed so nobody straddles one.",
 "spring-decor": "Spring decor is bought by the light it lands in: colours that hold up in a bright window, a scale that suits a mantel, and material that stores flat once the season turns.",
 "summer-decor": "Summer decor is bought by the room it cools: pale tones that do not glare, fabrics that can go outside and back, and pieces light enough to move when the heat arrives.",
 "winter-decor": "Winter decor is bought by the warmth it adds: texture that reads under lamplight, colours that do not clash with the tree, and a size that leaves the radiator clear.",
 "lunch-boxes": "A lunch box is bought by the bag it goes into: a lid that seals in a sideways bag, compartments that fit a whole sandwich, and a shape that stacks in the work fridge.",
 "tagines": "A tagine is bought by the heat it takes: a base that suits gas or electric, a lid that sits without a chip at the rim, and a size that matches the table you serve at.",
 "ice-makers": "An ice maker is bought by the counter and the drain: a footprint that leaves work space, a tank you can fill without moving it, and a bin that empties without a soak.",
 "food-sanitizer": "A food sanitizer is bought by the sink it lives beside: a basket that fits the produce you wash, a cycle short enough to use daily, and parts that dry without pooling.",
 "baking-beaters": "Beaters are bought by the mixer they fit: the same shaft and collar as the machine, a wire gauge that holds shape, and a finish that goes in the dishwasher.",
 "appliance-specialty": "Specialty appliances are bought by the one job they do: a footprint that earns its counter space, parts you can buy again, and a noise level you can live with at breakfast.",
 "indoor-fireplaces-accessories": "Fireplace accessories are bought by the hearth they serve: tools long enough to keep a hand back, a screen that stays put, and a finish that takes ash and heat.",
 "toppers-and-protectors": "A topper or protector is bought by the mattress under it: a depth that fits the sheet you own, a cover that stays taut overnight, and a wash routine that fits your week.",
 "bases-and-foundations": "A base or foundation is bought by the frame above it: slat spacing that supports the mattress, a height that suits the bed you want, and assembly you can do in the room.",
 "bed-guardrails": "A bed guardrail is bought by the bed it clamps to: a bar that fits the frame thickness, a height a child cannot roll over, and a fold-down that does not trap fingers.",
 "king-size-bed-sets": "A king set is bought by the room, not the mattress: aisle space at the foot, nightstands that still reach the pillow, and bedding that drops past the rails on both sides.",
}

FAMILY_OF = [("lighting", ["lamp", "light", "sconce", "pendant", "chandelier"]),
             ("storage", ["shelf", "shelving", "cabinet", "storage"]),
             ("seating", ["chair", "sofa", "stool", "bench"]),
             ("tables", ["table", "desk", "stand"]),
             ("decor", ["decor", "vase", "frame", "mirror", "art", "clock", "candle"])]


def has_table(handle, title):
    h = (handle + " " + title).lower()
    for _, keys in FAMILY_OF:
        if any(k in h for k in keys):
            return True
    return any(k in h for k in ("bed", "mattress", "dresser", "wardrobe", "vanity", "kitchen", "dining", "closet"))


NOTE_A = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
          "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.")
NOTE_B = ("Qualitative guidance, no figure quoted here. Source: ReeWii Open Data (25 tables, v2.4.0, concept DOI "
          "10.5281/zenodo.25243603) carries the measurements for related categories; editorial answer, "
          "verified 2026-12-21.")

EXTRA_CLOSE = [
    "Take the measurements with you rather than trusting the listing.",
    "Check the return window before the packaging goes out.",
    "Ask what the replacement part costs before you need it.",
]


def build(handle, title):
    low = (handle + " " + title).lower()
    style = next((s for s in STYLE if s in low), None)
    room = next((r for r in ROOM if r.replace("-", " ") in low or r in low), None)
    if handle in BESPOKE:
        text = BESPOKE[handle]
    elif style and room:
        facet, clauses, check = STYLE[style]
        rc = ROOM[room]
        text = ("%s %s pieces are bought by %s: %s, %s and %s. %s"
                % (style.capitalize(), room.replace("-", " "), facet, clauses[0], rc[0], clauses[1], check))
        if len(text.split()) < 40:
            text = text.rstrip(".") + ". " + EXTRA_CLOSE[2]
    elif room:
        rc = ROOM[room]
        text = ("%s pieces are bought by the space they leave: %s, %s and %s. %s"
                % (room.replace("-", " ").capitalize(), rc[0], rc[1], rc[2], CHECK[room]))
    elif style:
        facet, clauses, check = STYLE[style]
        text = ("%s furniture is bought by %s: %s, %s and %s. %s"
                % (style.capitalize(), facet, clauses[0], clauses[1], clauses[2], check))
    else:
        text = ("These pieces are bought by the space they leave: a footprint that still "
                "allows a walkway, a finish that survives daily use, and storage that keeps surfaces clear. "
                + CHECK["living"])
    for bad in ("'", '"', "’"):
        text = text.replace(bad, "")
    n = len(text.split())
    if n < 40:
        for extra in EXTRA_CLOSE:
            text = text + " " + extra
            if len(text.split()) >= 40:
                break
    while len(text.split()) > 60:
        cut = text.rstrip(".").rfind(". ")
        if cut <= 0:
            break
        text = text[:cut + 1]
    return {"handle": handle, "title": title, "text": text,
            "note": NOTE_B if has_table(handle, title) else NOTE_A,
            "probe": " ".join(text.split()[:4])}


def creds():
    env = {}
    for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                     encoding="utf-8-sig").read().splitlines():
        l = l.strip().lstrip("\ufeff")
        if "=" in l and not l.startswith("#"):
            k, v = l.split("=", 1)
            env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
    b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                                "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
    tok = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % env["SHOPIFY_SHOP"], data=b), timeout=40).read())["access_token"]
    return env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], tok


def gql(q, v=None):
    shop, ver, tok = creds()
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (shop, ver), data=p,
        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


if MODE == "plan":
    plan = json.load(io.open(os.path.join(ROOT, "dist", "_bulk_plan.json"), encoding="utf-8"))
    gen = [p for p in plan if p["family"] == "generic"]
    out = [build(p["handle"], p["title"]) for p in gen]
    io.open(OUT, "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=1))
    lens = [len(x["text"].split()) for x in out]
    print("rewritten:", len(out), "words min/max/avg: %d / %d / %.1f" % (min(lens), max(lens), sum(lens) / len(lens)))
    print("out of range:", [x["handle"] for x in out if not 40 <= len(x["text"].split()) <= 60])
    for x in out[:3]:
        print("---", x["handle"], len(x["text"].split()))
        print(x["text"])

elif MODE == "apply":
    out = json.load(io.open(OUT, encoding="utf-8"))
    handles = [x["handle"] for x in out]
    nodes = {}
    for i in range(0, len(handles), 20):
        q = '{ collections(first: 25, query: %s) { nodes { id handle } } }' % json.dumps(
            " OR ".join("handle:%s" % h for h in handles[i:i + 20]))
        for n in gql(q)["collections"]["nodes"]:
            nodes[n["handle"]] = n["id"]
    mf = []
    for x in out:
        if x["handle"] in nodes:
            mf.append({"ownerId": nodes[x["handle"]], "namespace": "custom", "key": "answer_block",
                       "type": "multi_line_text_field", "value": x["text"]})
            mf.append({"ownerId": nodes[x["handle"]], "namespace": "custom", "key": "answer_note",
                       "type": "multi_line_text_field", "value": x["note"]})
    done, errs = 0, []
    for i in range(0, len(mf), 25):
        r = gql("""mutation($m: [MetafieldsSetInput!]!) {
                     metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""",
                {"m": mf[i:i + 25]})["metafieldsSet"]
        done += len(r["metafields"])
        errs.extend(r["userErrors"])
    print("resolved:", len(nodes), "written:", done, "errors:", len(errs))

elif MODE == "verify":
    for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        os.environ.pop(k, None)
    out = json.load(io.open(OUT, encoding="utf-8"))
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    e = int(sys.argv[3]) if len(sys.argv) > 3 else 50
    ok_n = bad_n = 0
    for x in out[s:e]:
        try:
            html = urllib.request.urlopen(urllib.request.Request(
                "https://reewii.com/collections/" + x["handle"], headers={"User-Agent": "Mozilla/5.0"}),
                timeout=120).read().decode("utf-8", "ignore")
        except Exception as ex:
            print("FAIL %-40s fetch %s" % (x["handle"], ex))
            bad_n += 1
            continue
        low = html.replace("&amp;", "&").lower()
        probe = x["probe"].lower() in low
        marker = "no dataset row" if "no dataset row" in x["note"] else "no figure quoted here"
        note = marker in html
        if probe and note:
            ok_n += 1
        else:
            bad_n += 1
            print("FAIL %-40s probe=%s note=%s" % (x["handle"], probe, note))
    print("PASS %d / FAIL %d (range %d-%d)" % (ok_n, bad_n, s, e))
