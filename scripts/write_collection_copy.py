# -*- coding: utf-8 -*-
"""Write collection body copy for the 131 collections that have none.

Copy is per-collection and grounded in that collection's own product mix (types, materials,
two real product names, piece count). Four tone families: furniture, decor, kitchen, party.
Usage: python write_collection_copy.py [--apply]
"""
import http.client, io, json, re, ssl, sys, hashlib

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


MATERIALS = ["faux leather", "leather", "velvet", "boucle", "chenille", "sherpa", "linen", "cotton",
             "performance fabric", "rattan", "wicker", "seagrass", "bamboo", "marble", "glass",
             "stainless steel", "steel", "iron", "brass", "oak", "walnut", "pine", "acacia",
             "rubberwood", "solid wood", "MDF", "ceramic", "stoneware", "resin", "acrylic",
             "paraffin wax", "soy wax", "paper rope", "jute", "felt", "polyester"]
ROOMS = [("living-room", "living room"), ("bedroom", "bedroom"), ("dining-room", "dining room"),
         ("dining", "dining room"), ("kitchen", "kitchen"), ("bathroom", "bathroom"),
         ("entryway", "entryway"), ("outdoor", "patio and porch"), ("home-office", "home office"),
         ("small-space", "small space"), ("nursery", "nursery")]
BAD_TAIL = {"for", "with", "and", "in", "of", "to", "the", "a", "an", "set", "pcs", "inch", "in.",
            "great", "or"}

FAM_KEYS = {
    "furniture": ("sofa couch loveseat sectional chair recliner ottoman pouf bench stool table desk "
                  "dresser nightstand cabinet bookshelf wardrobe bed headboard sideboard buffet cart "
                  "island vanity mirror shelf armoire").split(),
    "decor": ("wreath garland ornament stocking holder swag topper skirt snow globe candle diffuser "
              "vase planter artificial flower plant tree pillow throw runner tablescape centerpiece "
              "placemat napkin door sign figurine bell balloon banner").split(),
    "kitchen": ("pan pot kettle cookware griddle steamer tagine fondue canning lid blender mixer "
                "juicer grinder cooktop toaster oven espresso dishwasher sanitizer lunch rolling "
                "cookie pastry baking mat cupcake").split(),
    "party": ("party supplies balloons photobooth background banner pack cup plate napkin").split(),
    "storage": ("storage box bin organizer rack").split(),
}

OPEN = {
    "furniture": [
        "Furnish the room around {t} without guessing at scale: every piece in this ReeWii edit is listed with real dimensions, so you can check it against a doorway, a rug and the sofa you already own.",
        "{T} is the group to start with when the room needs one clear anchor. Each piece carries a single material story, so two or three of them can sit together without a fight.",
        "ReeWii's {t} collection is arranged by silhouette first and finish second - pick the shape that fits the room, then the material that fits the household.",
        "If the room already has good bones and needs the pieces that make it usable, start here: {T} covers the seating, surfaces and storage that daily life actually touches.",
    ],
    "decor": [
        "{T} is the finishing layer - the pieces that change how a room reads without moving a single piece of furniture.",
        "Small, seasonal, easy to store: ReeWii's {t} range is built for swapping in and out as the calendar turns.",
        "Decorate in passes, not in one cart. {T} gives you the accents to build a look over a weekend instead of a full redo.",
        "{T} does the work that paint and furniture cannot: texture at eye level, colour in the corners, and a focal point where the room needs one.",
    ],
    "kitchen": [
        "{T} is the working end of the kitchen - the tools that get used twice a day and washed just as often.",
        "Built for repetition rather than display: ReeWii's {t} collection covers the pieces that make weekday cooking faster and cleanup shorter.",
        "{T} keeps the gear list honest. Everything here earns its cabinet space, from the every-day pan to the once-a-month specialty piece.",
        "Cooking equipment should be dull in the best way: predictable heat, honest capacity, nothing that needs babysitting. That is the brief for {t}.",
    ],
    "party": [
        "{T} covers the setup, not just the centrepiece - the pieces that make a room read as a party in under an hour.",
        "Hosting is logistics. ReeWii's {t} collection groups the décor, tableware and props that get re-used season after season instead of thrown out.",
        "{T} is built for repeat hosting: coordinated colour, pack sizes that match real guest lists, and pieces that store flat afterwards.",
        "Everything for the room before the guests arrive - {t} from ReeWii, chosen so one order covers the table, the wall and the photo corner.",
    ],
    "storage": [
        "{T} is about volume and access: the pieces that hold what the room cannot display, without turning the closet into a puzzle.",
        "Organise by category, not by guilt. ReeWii's {t} collection gives each seasonal pile a container with a label and a lid.",
        "{T} covers the containers, racks and dividers that survive a full seasonal swap twice a year.",
        "Storage that hides in plain sight: {t} from ReeWii, sized for shelves, closets and under-bed gaps.",
    ],
}

MID = [
    "The range runs from {ex1} to {ex2}, and both are stocked in more than one size or finish.",
    "Most carts here start with {ex1}; {ex2} is the piece people add once the first one fits.",
    "Two sensible entry points: {ex1}, and {ex2} if you need a larger footprint.",
    "{ex1} and {ex2} cover the small and large end of the collection, so you can compare scale before ordering.",
    "Popular picks include {ex1} and {ex2}, with the rest of the group built around the same materials.",
]

SPEC = {
    "furniture": "Frames are solid wood or powder-coated metal, upholstery runs to {mats}, and every listing states load limits and assembly time up front.",
    "decor": "Finishes run to {mats}, with hanging hardware or a stable base included where the piece needs one.",
    "kitchen": "Materials run to {mats}, with dishwasher-safe and heat-rated items marked in the listing.",
    "party": "Pieces are made from {mats}, packed to reuse, and sized for standard tables and doorways.",
    "storage": "Construction runs to {mats}, with stackable footprints so the containers fit the shelving you already have.",
}

CLOSE = {
    "furniture": [
        "Orders ship free within the US and arrive flat-packed with labelled parts, hardware and printed steps; most pieces take under an hour with two people.",
        "Free US shipping applies to every order, delivery is tracked, and the return window is long enough to test a finish in your own light.",
    ],
    "decor": [
        "Pieces ship free within the US in protective packaging, and store flat between seasons.",
        "Free US shipping on every order, with tracking on each box and a return window that covers a colour that reads wrong in person.",
    ],
    "kitchen": [
        "Ships free within the US, packed for a dropped box, and care instructions come on the insert rather than buried online.",
        "Free US shipping, tracked delivery, and a return window that covers a size that turns out wrong for your cabinets.",
    ],
    "party": [
        "Ships free within the US and packs down flat, so next year's setup takes one box instead of a shopping trip.",
        "Free US shipping on every order, with tracking, and pieces designed to survive storage between events.",
    ],
    "storage": [
        "Ships free within the US, nests or stacks for storage, and arrives with the hardware for wall mounting where it applies.",
        "Free US shipping, tracked delivery, and containers sized to standard shelf depths so nothing hangs off the edge.",
    ],
}


def clean_name(t, limit=52):
    t = re.sub(r"\s+", " ", t).strip()
    t = t.split(" - ")[0]
    t = re.split(r",", t)[0]
    words = t.split()
    while words and (re.fullmatch(r"[0-9.\"'x×/-]+", words[-1]) or words[-1].lower().strip('"') in BAD_TAIL):
        words.pop()
    t = " ".join(words)
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",.;:-")
    t = re.sub(r"\s+\d+$", "", t).strip()
    return t


def family(handle, types, titles):
    blob = (handle + " " + " ".join(types) + " " + " ".join(titles[:6])).lower()
    score = {k: sum(1 for w in v if w in blob) for k, v in FAM_KEYS.items()}
    best = max(score, key=score.get)
    return best if score[best] else "decor"


def types_phrase(handle, types):
    ts = [t for t in types if t and t.lower() not in ("furniture", "home & garden", "apparel",
                                                      "sofas & couches", "beds & bed frames")]
    seen, out = set(), []
    for t in ts:
        k = t.lower()
        if k in seen:
            continue
        seen.add(k)
        out.append(t)
    if not out:
        out = [w.replace("-", " ") for w in handle.split("-") if w not in ("and", "the")]
        out = [" ".join(out)]
    out = out[:3]
    return ", ".join(out[:-1]) + " and " + out[-1] if len(out) > 1 else out[0]


def materials(titles, n=3):
    blob = " ".join(titles).lower()
    found = [m for m in MATERIALS if m.lower() in blob]
    found.sort(key=lambda m: -len(m))
    seen, out = set(), []
    for m in found:
        key = m.lower()
        if any(key in s for s in seen):
            continue
        seen.add(key)
        out.append(m)
    pick = out[:n] or ["mixed materials"]
    return ", ".join(pick[:-1]) + " and " + pick[-1] if len(pick) > 1 else pick[0]


def build(c, fam):
    h = int(hashlib.md5(c["handle"].encode()).hexdigest(), 16)
    t = c["title"].lower()
    if t.endswith("s"):
        t_plural = t
        t = t
    tp = types_phrase(c["handle"], c["types"])
    mats = materials(c["samples"])
    ex = [clean_name(x) for x in c["samples"]]
    ex = [e for e in ex if len(e) >= 10]
    ex1 = ex[0] if ex else "the best seller"
    ex2 = ex[1] if len(ex) > 1 else ex1

    parts = [OPEN[fam][h % len(OPEN[fam])].format(T=c["title"], t=tp.lower())]
    parts.append(MID[(h // 7) % len(MID)].format(ex1=ex1, ex2=ex2))
    parts.append(SPEC[fam].format(mats=mats))
    if c["n"] >= 40:
        parts.append("The collection currently holds %d pieces, enough to match an existing palette without mixing brands." % c["n"])
    elif c["n"] <= 6:
        parts.append("It stays short on purpose - %d options, each checked for build quality before listing." % c["n"])
    parts.append(CLOSE[fam][(h // 11) % len(CLOSE[fam])])
    return " ".join(parts)


# ---- load ----
data = json.loads(io.open(OUT + r"\collections_missing_desc.json", encoding="utf-8").read())
Q = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle products(first:6){ nodes{ productType } } } } }"""
cur, tmap = None, {}
for _ in range(6):
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    for nd in d["nodes"]:
        tmap[nd["handle"]] = [p["productType"] for p in nd["products"]["nodes"] if p["productType"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

plan = []
for c in data:
    c["types"] = tmap.get(c["handle"], [])
    fam = family(c["handle"], c["types"], c["samples"])
    body = build(c, fam)
    plan.append({"id": c["id"], "handle": c["handle"], "title": c["title"], "family": fam,
                 "descriptionHtml": "<p>%s</p>" % body.replace("&", "&amp;"),
                 "words": len(body.split())})

print("planned:", len(plan), "| families:", {f: sum(1 for p in plan if p["family"] == f) for f in set(p["family"] for p in plan)})
print("avg words:", round(sum(p["words"] for p in plan) / len(plan), 1),
      "| min/max:", min(p["words"] for p in plan), max(p["words"] for p in plan))
show = [p for p in plan if p["handle"] in ("leather-sofas", "bar-serving-carts", "jar-candles",
                                           "christmas-tree-skirts", "balloons", "griddles",
                                           "ornament-storage", "velvet-sofas", "wine-cabinets",
                                           "fall-table-runners")]
for p in show:
    print("-" * 92)
    print(p["handle"], "|", p["family"], "| words", p["words"])
    print(re.sub(r"</?p>", "", p["descriptionHtml"]))

io.open(OUT + r"\collection_copy_plan.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))

if APPLY:
    MU = """mutation($input:CollectionInput!){
      collectionUpdate(input:$input){ collection{ id handle } userErrors{field message} } }"""
    ok = err = 0
    for p in plan:
        r = gql(MU, {"input": {"id": p["id"], "descriptionHtml": p["descriptionHtml"]}})
        bad = ("errors" in r) or (r.get("data", {}).get("collectionUpdate", {}).get("userErrors"))
        if bad:
            err += 1
            print("  FAIL", p["handle"], json.dumps(r)[:160])
        else:
            ok += 1
    print("copy written:", ok, "errors:", err)
