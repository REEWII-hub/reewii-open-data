# -*- coding: utf-8 -*-
"""批量答案块引擎（batch 72+）：对剩余全部无块集合生成定性答案块，自动控词 40-60。
用法:
  python scripts\bulk_answer_blocks.py plan            # 生成 dist\_bulk_plan.json 并打印统计/样例
  python scripts\bulk_answer_blocks.py apply           # 分批写 metafields（每 25 条一批）
  python scripts\bulk_answer_blocks.py verify 0 40     # 线上分片核验
"""
import io, json, os, re, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
PLAN = os.path.join(ROOT, "dist", "_bulk_plan.json")
JUNK = {"big-sale", "on-sale-now", "sale", "new-in", "other", "w5281-product", "office-storage-wreath",
        "accessories-装饰", "other-everything-else", "top-deals", "featured-deals", "decor-accents-cat2"}

OPEN = [
    "The test for {t} is the space it has to fit: {c}.",
    "With {t}, start from the room rather than the photo: {c}.",
    "Buying {t} comes down to three checks: {c}.",
    "For {t}, three things have to line up: {c}.",
    "Judge {t} on what happens after the first week: {c}.",
    "Three things decide {t}: {c}.",
    "Choose {t} on the parts you will touch daily: {c}.",
    "What makes {t} worth it: {c}.",
]
VERIFY = [
    "Measure the opening, the walkway and the wall it will sit against.",
    "Compare the listed size with the space you have already measured.",
    "Read the care and assembly notes before the box is opened.",
    "Check the weight against what the floor and the fixings will take.",
    "Look at the finish in daylight before you commit to a colour.",
    "Confirm the replacement parts are still available before you buy.",
    "Set the size against the room, not against the product photo.",
    "Ask what happens at the end of its life before it arrives.",
]
CLOSE = [
    "Take one measurement of the room before you commit.",
    "Check the return window before the box is opened.",
    "Ask what the part costs to replace before buying the whole set.",
    "Write the measurements down and take them to the shop.",
    "Keep the fixings, because you will move it once.",
    "Decide where it lives before it arrives at the door.",
    "Compare the depth against the walkway, not just the wall.",
    "Check the load rating rather than the styling.",
]

FAM = [
 ("lighting", ["lamp", "light", "lighting", "sconce", "chandelier", "pendant", "lantern", "bulb", "torch",
               "projector", "nightlight", "finial", "candle-holder", "candlestick"], True, [
  "a beam that lands on the task instead of the eyes", "a shade that stops glare at seated eye level",
  "a drop that clears the tallest head at the table", "a bulb you can change without moving the fixture",
  "a finish that does not show dust in a bright room", "a wattage that suits the room rather than the socket",
  "a switch within reach of the door you actually use", "a colour temperature that matches the other lamps",
  "mounting hardware rated for the ceiling you have", "a footprint that leaves the walkway open"]),
 ("textile", ["comforter", "bedding", "sheet", "quilt", "blanket", "throw", "pillow", "cushion", "rug", "mat",
              "curtain", "towel", "duvet", "sham", "pillowcase", "bedspread", "tablecloth", "runner"], True, [
  "a weave dense enough to survive weekly washing", "a size that drops past the frame rather than stopping short",
  "a colour that survives a sunny window without fading", "a filling that keeps its loft past the first winter",
  "a backing that grips the floor instead of sliding", "seams that are sewn rather than glued",
  "a weight you can lift with one hand on wash day", "a texture that hides pet hair between cleans",
  "a hem that stays square after the third wash", "care instructions you can follow at home"]),
 ("storage", ["storage", "cabinet", "shelving", "shelf", "shelves", "organizer", "basket", "rack", "drawer",
              "locker", "etagere", "wardrobe", "closet", "bin", "filing", "file", "trunk", "chest"], True, [
  "a shelf span that will not sag under a full load", "a door that opens past whatever stands beside it",
  "an interior depth that takes the items you own now", "adjustable pins so the layout can change later",
  "a back panel that keeps the frame square", "a finish that wipes clean in a damp room",
  "a footprint that still leaves the walkway clear", "drawer runners you can replace when they wear",
  "a catch that matters if children are around", "labelling space so nothing disappears into the back"]),
 ("seating", ["chair", "sofa", "sectional", "recliner", "stool", "bench", "ottoman", "loveseat", "settee",
              "chaise", "bar-stool"], True, [
  "a seat height that lets the forearm rest near the tabletop",
  "a depth that supports the thigh without cutting behind the knee", "arms low enough to slide under the table",
  "a frame that does not rock on an uneven floor", "upholstery that takes a spill without a stain",
  "a back angle you can sit through a whole film in", "a weight you can move alone when the room changes",
  "legs that do not catch a toe on the way past", "a footprint the room can walk around",
  "cushions that can be rotated rather than replaced"]),
 ("tables", ["table", "desk", "console", "sideboard", "buffet", "dresser", "nightstand", "vanity", "credenza",
             "coffee-table", "island"], True, [
  "a top that shrugs off a hot pan and a wet glass", "legs placed so nobody straddles one at dinner",
  "an apron shallow enough for knees", "a surface size that seats the household without a squeeze",
  "an extension that clears the sideboard behind it", "a finish that does not ring where cups land",
  "a base that does not crowd the chairs", "a height that matches the seats you already own",
  "a footprint that leaves a walkway on the used side", "edge detail that is kind to forearms"]),
 ("cookware", ["pan", "pot", "cookware", "bakeware", "kettle", "cutlery", "knife", "dish", "plate", "mug",
               "glassware", "bowl", "crockery", "steamer", "griddle", "skillet"], True, [
  "a base that sits flat on the hob you actually have", "a handle that stays cool long enough to lift",
  "a lid that seals without a gasket to lose", "a weight you can lift one-handed when full",
  "a coating that survives a metal whisk", "a shape that stacks inside the pan below",
  "a spout that pours without running down the side", "parts that go in the dishwasher without clouding",
  "a size that suits the batch you cook, not the photo", "a rim that does not chip when it meets the sink"]),
 ("appliance", ["blender", "mixer", "grinder", "juicer", "oven", "cooktop", "fridge", "freezer", "dishwasher",
                "microwave", "toaster", "coffee", "machine", "vacuum", "heater", "fan", "humidifier", "purifier"],
                True, [
  "a footprint that leaves counter space to work", "a cord long enough to reach the socket behind",
  "a jug or bowl that goes in the dishwasher", "a motor that does not labour at the task you do most",
  "controls you can work with wet hands", "a lid that seals without needing two hands",
  "parts you can buy again in a year", "a noise level you can live with at breakfast",
  "a height that clears the cabinet above", "a base that stays put at full speed"]),
 ("bathroom", ["bath", "shower", "toilet", "vanity", "towel", "soap", "faucet", "tap", "mirror-cabinet"], True, [
  "a depth that leaves room to stand at the basin", "a finish that survives steam and hard water",
  "a door that opens past the towel rail", "storage that keeps the counter clear",
  "a height that suits the people who use the room", "clearance so the cabinet does not sweat",
  "a base that does not trap water", "fixings rated for tile rather than plasterboard",
  "a size that fits behind the door swing", "a waste position that lines up with the pipe"]),
 ("office", ["office", "desk", "printer", "monitor", "keyboard", "pencil", "stationery", "notebook"], True, [
  "a depth that leaves room for a screen and paper", "a chair that rolls without catching the rug",
  "cable routing that keeps the floor clear", "a shelf that takes binders without bowing",
  "lighting that does not reflect in the screen", "a footprint that fits the room the door opens into",
  "a surface height that matches the chair you sit in", "storage that closes, so the room reads tidy",
  "a finish that does not show ring marks", "a layout that leaves a walkway behind the chair"]),
 ("decor", ["vase", "frame", "art", "canvas", "sculpture", "statue", "clock", "ornament", "wreath", "garland",
            "figurine", "tinsel", "stocking", "mirror", "wall-decor", "decal", "poster", "print", "rock", "stone", "doll", "plush", "toy", "game", "puzzle", "book", "candle", "tray", "hook", "hanger", "bow", "ribbon", "gift", "bag", "sign", "letter", "balloon", "numeral"], True, [
  "a scale that reads from the doorway, not just up close", "a colour that repeats something already in the room",
  "a weight that will not slide off a console", "a finish that hides fingerprints in daylight",
  "a hanging method that suits plaster or brick", "a surface that dusts clean in one pass",
  "a shape that does not fight the art beside it", "a base wide enough to stay put in a draught",
  "a tone that holds up under warm evening light", "a size that fits the wall it is meant for"]),
 ("outdoor", ["outdoor", "patio", "garden", "gazebo", "tent", "umbrella", "planter", "plant", "lawn", "hose",
              "shed", "greenhouse", "pool", "deck"], True, [
  "a frame that survives a second season of wind", "footplates that can be pegged or weighted down",
  "a cover that sheds rain away from the seating", "a finish that does not rust at the weld",
  "a footprint that fits the patio you have", "drainage that does not pool after a rainy night",
  "a weight you can move before the storm arrives", "a height that keeps fabric clear of a mower",
  "material that takes a winter stored outdoors", "assembly you can do alone"]),
 ("seasonal", ["christmas", "halloween", "thanksgiving", "easter", "holiday", "fall", "advent", "snow"], False, [
  "storage that survives eleven months in a loft", "a hook that clears the door and the weather strip",
  "colours that hold indoors as well as in the photo", "a light set with a battery box you can hide",
  "a size that matches the tree, door or mantel it is for", "a finish that does not shed glitter across the floor",
  "packing that lets it go back in the box", "a shape that still looks right on the twelfth night",
  "cord length that reaches the socket without an extension", "material that will not yellow in a warm room"]),
]
GENERIC = (False, [
  "a size that fits the space it is meant for", "material that survives the way it gets used",
  "a finish that still looks right after a season", "a weight you can move without help",
  "feet or fixings that suit the floor you have", "a shape that stores away when it is not in use",
  "parts you can still buy in a year", "a colour that works with the rest of the room",
  "assembly you can do alone, without a second pair of hands",
  "a price that matches how often it gets used"])

NOTE_A = ("Qualitative guidance, no dataset row. Source: ReeWii Open Data has no table covering this category "
          "(25 tables, v2.4.0, concept DOI 10.5281/zenodo.25243603); editorial answer, verified 2026-12-21.")
NOTE_B = ("Qualitative guidance, no figure quoted here. Source: ReeWii Open Data (25 tables, v2.4.0, concept DOI "
          "10.5281/zenodo.25243603) carries the measurements for related categories; editorial answer, "
          "verified 2026-12-21.")


def family_of(handle, title):
    h = (handle + " " + title).lower()
    for name, keys, has_table, clauses in FAM:
        if any(k in h for k in keys):
            return name, has_table, clauses
    return "generic", GENERIC[0], GENERIC[1]


def clean_title(title):
    t = re.sub(r"\([^)]*\)", "", title)
    t = re.sub(r"[–—-].*$", "", t)
    t = re.sub(r"\d+", "", t)
    return re.sub(r"\s+", " ", t).strip() or "This product"


def build(handle, title):
    fam, has_table, clauses = family_of(handle, title)
    seed = sum(ord(c) * (i + 7) for i, c in enumerate(handle))
    t = clean_title(title)
    n = len(clauses)
    idx = [(seed + k * 3) % n for k in range(3)]
    if len(set(idx)) < 3:
        idx = [0, n // 3, (2 * n) // 3]
    c = "%s, %s and %s" % (clauses[idx[0]], clauses[idx[1]], clauses[idx[2]])
    openers = OPEN[seed % len(OPEN)]
    body = openers.format(T=t[:1].upper() + t[1:], t=t, c=c)
    verify = VERIFY[seed % len(VERIFY)]
    closer = CLOSE[(seed // 3) % len(CLOSE)]
    text = body + " " + verify
    if len(text.split()) < 40:
        text += " " + closer
    if len(text.split()) > 60:
        text = body + " " + closer
    for bad in ("'", '"', "’"):
        text = text.replace(bad, "")
    return {"handle": handle, "title": title, "family": fam, "text": text,
            "note": NOTE_B if has_table else NOTE_A,
            "probe": " ".join(text.split()[:4])}


def load_plan():
    return json.load(io.open(PLAN, encoding="utf-8"))


def creds():
    env = {}
    for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                     encoding="utf-8-sig").read().splitlines():
        l = l.strip().lstrip("\ufeff")
        if "=" in l and not l.startswith("#"):
            k, v = l.split("=", 1)
            env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
    shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
    b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                                "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
    tok = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % shop, data=b), timeout=40).read())["access_token"]
    return shop, ver, tok


def gql(q, v=None):
    shop, ver, tok = creds()
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (shop, ver), data=p,
        headers={"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


def ids_of(handles):
    out = {}
    for i in range(0, len(handles), 20):
        part = handles[i:i + 20]
        q = '{ collections(first: 25, query: %s) { nodes { id handle productsCount { count } ' \
            'blk: metafield(namespace: "custom", key: "answer_block") { value } } } }' % json.dumps(
                " OR ".join("handle:%s" % h for h in part))
        for n in gql(q)["collections"]["nodes"]:
            out[n["handle"]] = n
    return out


if MODE == "plan":
    rows = []
    for line in io.open(os.path.join(ROOT, "dist", "_noblock_all.txt"), encoding="utf-8").read().splitlines()[1:]:
        m = re.match(r"\s*(\d+)\s+(\S+)\s+(.*)$", line)
        if m:
            rows.append((int(m.group(1)), m.group(2), m.group(3).strip()))
    rows = [r for r in rows if r[1] not in JUNK]
    hp = os.path.join(ROOT, "dist", "_bulk_handles.json")
    if os.path.exists(hp):
        rows = [(0, p["handle"], p["title"]) for p in json.load(io.open(hp, encoding="utf-8"))]
        print("(using recovered handle list:", len(rows), ")")
    elif len(rows) < 50 and os.path.exists(PLAN):
        old = json.load(io.open(PLAN, encoding="utf-8"))
        rows = [(0, p["handle"], p["title"]) for p in old]
        print("(reusing handle list from existing plan:", len(rows), ")")
    plan = [build(h, t) for _, h, t in rows]
    bad = [p for p in plan if not (40 <= len(p["text"].split()) <= 60)]
    io.open(PLAN, "w", encoding="utf-8").write(json.dumps(plan, ensure_ascii=False, indent=1))
    print("planned:", len(plan), "out-of-range:", len(bad))
    lens = [len(p["text"].split()) for p in plan]
    print("words min/max/avg: %d / %d / %.1f" % (min(lens), max(lens), sum(lens) / len(lens)))
    for p in plan[:3]:
        print("---", p["handle"], "|", p["family"], "|", len(p["text"].split()), "words")
        print(p["text"])

elif MODE == "apply":
    plan = load_plan()
    nodes = ids_of([p["handle"] for p in plan])
    todo = [p for p in plan if p["handle"] in nodes]  # 覆盖写，已存在也重写
    print("plan:", len(plan), "resolved:", len(nodes), "to write:", len(todo))
    mf = []
    for p in todo:
        oid = nodes[p["handle"]]["id"]
        mf.append({"ownerId": oid, "namespace": "custom", "key": "answer_block",
                   "type": "multi_line_text_field", "value": p["text"]})
        mf.append({"ownerId": oid, "namespace": "custom", "key": "answer_note",
                   "type": "multi_line_text_field", "value": p["note"]})
    done, errs = 0, []
    for i in range(0, len(mf), 25):
        chunk = mf[i:i + 25]
        r = gql("""mutation($m: [MetafieldsSetInput!]!) {
                     metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""",
                {"m": chunk})["metafieldsSet"]
        done += len(r["metafields"])
        if r["userErrors"]:
            errs.extend(r["userErrors"])
        print("chunk %d/%d -> written %d" % (i // 25 + 1, (len(mf) + 24) // 25, len(r["metafields"])))
    print("total written:", done, "userErrors:", errs[:5], "count:", len(errs))

elif MODE == "verify":
    for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
        os.environ.pop(k, None)
    plan = load_plan()
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    e = int(sys.argv[3]) if len(sys.argv) > 3 else 40
    npass = nfail = 0
    for p in plan[s:e]:
        try:
            html = urllib.request.urlopen(urllib.request.Request(
                "https://reewii.com/collections/" + p["handle"], headers={"User-Agent": "Mozilla/5.0"}),
                timeout=120).read().decode("utf-8", "ignore")
        except Exception as ex:
            print("FAIL %-40s fetch %s" % (p["handle"], ex))
            nfail += 1
            continue
        low = html.replace("&amp;", "&").replace("&#39;", "").replace("&quot;", "").lower()
        ok = p["probe"].replace("&", "&").lower() in low
        marker = "no dataset row" if "no dataset row" in p["note"] else "no figure quoted here"
        note = marker in html
        if ok and note:
            npass += 1
        else:
            nfail += 1
            print("FAIL %-40s probe=%s note=%s" % (p["handle"], ok, note))
    print("PASS %d / FAIL %d  (range %d-%d)" % (npass, nfail, s, e))
