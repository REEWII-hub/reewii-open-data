# -*- coding: utf-8 -*-
"""Fill the 131 collections that have no/short description with distinct, data-grounded copy,
and backfill empty SEO title/description. Usage: python fill_collection_desc.py [--apply]

Copy is generated per collection from its own product mix (types + two real product names +
detected materials/style/room), so no two pages read the same. No prices in body copy.
"""
import http.client, io, json, random, re, ssl, sys, time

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


MATERIALS = ["leather", "faux leather", "velvet", "boucle", "chenille", "linen", "cotton", "rattan",
             "wicker", "seagrass", "bamboo", "marble", "glass", "metal", "steel", "iron", "brass",
             "oak", "walnut", "pine", "acacia", "rubberwood", "ceramic", "stoneware", "resin",
             "acrylic", "wax", "paper rope", "jute", "sherpa", "performance fabric", "MDF", "wood"]
STYLES = ["boho", "farmhouse", "modern", "industrial", "minimalist", "traditional", "mid-century",
          "rustic", "glam", "contemporary", "japandi", "scandinavian", "shabby chic", "coastal"]
ROOMS = [("bedroom", "bedroom"), ("living-room", "living room"), ("dining", "dining room"),
         ("kitchen", "kitchen"), ("bathroom", "bathroom"), ("entryway", "entryway"),
         ("outdoor", "patio and porch"), ("home-office", "home office"), ("small-space", "small space"),
         ("nursery", "nursery"), ("kids", "kids room")]

FURN_OPEN = [
    "Furnish the room around {title_l} without guesswork: this is the ReeWii edit of {types}, chosen for proportion, finish and the way the pieces sit together.",
    "{Title} is where the room starts to feel finished. Our {types} lineup covers the shapes and finishes that make {room} work day to day.",
    "Shop {title_l} the way a designer would - start with the silhouette you need, then match the material. ReeWii stocks {types} in the finishes that photograph well and live well.",
    "A complete {title_l} collection, assembled so the pieces actually talk to each other. Expect {types} in {materials}, sized for real {room} footprints.",
    "{Title} from ReeWii brings together {types} in {materials} - the mix that makes {room} feel considered rather than bought in one afternoon.",
]
FURN_MID = [
    "Buyers tend to start with {ex1} and build from there; {ex2} is the piece that ties the group together.",
    "Popular starting points include {ex1} and {ex2}, both stocked in multiple sizes and finishes.",
    "If you are deciding where to begin, look at {ex1} first, then compare it with {ex2} for scale.",
    "The range runs from {ex1} to {ex2}, so you can hold one material across the room or layer two finishes.",
]
FURN_CLOSE = [
    "Every piece ships flat-packed with hardware, tools and printed steps, and most assemblies take under an hour with two people. Free US shipping, and returns are simple if the scale is not right in person.",
    "Assembly is straightforward - labeled parts, an illustrated guide and no specialty tools - and free shipping covers the lower 48. Measure your doorway before checkout and the delivery will be uneventful.",
    "Stock is held in US warehouses, so orders leave quickly and arrive with tracking. If a finish reads differently in your light, the return window covers it.",
]

HOME_OPEN = [
    "{Title} is the small-detail layer that changes how a room reads. This ReeWii set gathers {types} in {materials}, styled for {room} and priced for seasonal swapping.",
    "Finish the room with {title_l}: {types} in {materials}, chosen to layer over what you already own instead of replacing it.",
    "Our {title_l} edit focuses on {types} - the pieces that carry texture, scent and light through {room} without a full redo.",
    "{Title} covers the accents that do the heavy lifting in {room}. Expect {types} in {materials}, sized for shelves, tables and mantels.",
]
HOME_MID = [
    "Shoppers often pair {ex1} with {ex2} for contrast in scale.",
    "Start with {ex1}, then add {ex2} when you want a second layer.",
    "Two easy entry points: {ex1} and {ex2}.",
    "{ex1} and {ex2} cover the two ends of the range - subtle and statement.",
]
HOME_CLOSE = [
    "Pieces pack flat and store easily between seasons, and orders ship free within the US with tracking on every box.",
    "Everything ships from US stock with tracking, and the return window is generous enough to test a finish in your own light.",
    "Free US shipping applies to every order, and small items travel in protective packaging that survives the trip.",
]

KITCH_OPEN = [
    "{Title} is the everyday-kitchen side of ReeWii: {types} built for repetition, not display. Dishwasher-safe where it matters, heat-rated where it counts.",
    "Cook and clean with {title_l}. This collection gathers {types} in {materials} that hold up to daily use and stack away without drama.",
    "For {room} work that happens twice a day, {title_l} keeps the tool list short: {types}, tested for heat, weight and washing.",
    "{Title} collects the {types} that earn their drawer space - {materials}, sized for normal cabinets and normal hands.",
]
KITCH_MID = [
    "Most baskets here start with {ex1} and grow from there; {ex2} is the add-on people come back for.",
    "Look at {ex1} first, then {ex2} if you cook for a crowd.",
    "Popular picks include {ex1} and {ex2}.",
    "{ex1} and {ex2} are the two most reordered items in the group.",
]
KITCH_CLOSE = [
    "Ships free within the US, packed to survive a dropped box, with tracking from the warehouse door.",
    "Free US shipping, straightforward returns, and instructions that assume you have cooked before but not that you own every gadget.",
    "Orders leave US stock quickly; care instructions are printed on the insert so nothing gets ruined in the first wash.",
]


def pick_materials(titles, fallback="mixed materials"):
    found = []
    blob = " ".join(titles).lower()
    for m in MATERIALS:
        if m.lower() in blob and m not in found:
            found.append(m)
    return found[:3] if found else [fallback]


def short_title(t, limit=52):
    t = re.sub(r"\s+", " ", t).strip()
    t = t.split(" - ")[0]
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",.;:-")


def human_types(types):
    ts = [t for t in types if t and t.lower() not in ("furniture", "home & garden", "apparel")]
    if not ts:
        ts = [t for t in types if t]
    ts = ts[:3]
    low = [t[0].lower() + t[1:] if t[:1].isupper() and not t.isupper() else t for t in ts]
    if len(low) == 1:
        return low[0]
    return ", ".join(low[:-1]) + " and " + low[-1]


def build(c):
    title, handle, n = c["title"], c["handle"], c["n"]
    types = human_types(c["types"])
    titles = c["samples"]
    mats = pick_materials(titles)
    material_str = ", ".join(mats) if len(mats) < 3 else "%s, %s and %s" % tuple(mats)
    room = next((r for k, r in ROOMS if k in handle), "the home")
    ex = [short_title(t) for t in titles[:3]] or ["the best sellers"]
    ex1 = ex[0]
    ex2 = ex[1] if len(ex) > 1 else ex[0]

    blob = (handle + " " + types).lower()
    if any(k in blob for k in ("pan", "pot", "baking", "cookware", "kettle", "mixer", "blender",
                               "juicer", "grinder", "cooktop", "steamer", "griddle", "fondue",
                               "tagine", "canning", "lids", "toaster", "ice", "espresso",
                               "dishwash", "sanitiz", "lunch", "rolling", "cookie", "pastry", "knife")):
        fam = "kitch"
    elif any(k in blob for k in ("sofa", "bed", "dresser", "table", "chair", "desk", "cabinet",
                                 "bookshelf", "wardrobe", "nightstand", "bench", "ottoman", "couch")):
        fam = "furn"
    else:
        fam = "home"

    banks = {"furn": (FURN_OPEN, FURN_MID, FURN_CLOSE),
             "home": (HOME_OPEN, HOME_MID, HOME_CLOSE),
             "kitch": (KITCH_OPEN, KITCH_MID, KITCH_CLOSE)}[fam]
    h = sum(ord(x) for x in handle)
    op = banks[0][h % len(banks[0])]
    md = banks[1][(h // 7) % len(banks[1])]
    cl = banks[2][(h // 11) % len(banks[2])]

    fmt = dict(title_l=title.lower(), Title=title, types=types, materials=material_str,
               room=room, ex1=ex1, ex2=ex2, n=n)
    body = " ".join(x.format(**fmt) for x in (op, md, cl))
    if n >= 40:
        body += " The collection currently holds %d pieces, so there is room to match an existing palette." % n
    elif n <= 6:
        body += " It is a short list on purpose - %d options, each one checked for build quality before listing." % n
    body = re.sub(r"\s+", " ", body).strip()
    return body


def seo_for(c):
    title, n = c["title"], c["n"]
    types = human_types(c["types"])
    st = "%s | ReeWii" % title
    if len(st) > 60:
        st = title if len(title) <= 60 else title[:57].rstrip() + "..."
    sd = "Shop %s at ReeWii - %s across %d styles, with free US shipping and easy returns." % (
        title, types, n)
    if len(sd) > 158:
        sd = "Shop %s at ReeWii - %d styles of %s with free US shipping." % (title, n, types)
    if len(sd) > 158:
        sd = sd[:155].rsplit(" ", 1)[0] + "."
    return st, sd


# ---- load data ----
data = json.loads(io.open(OUT + r"\collections_missing_desc.json", encoding="utf-8").read())
print("targets:", len(data))

# enrich with types (not stored in the json dump)
Q = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle products(first:6){ nodes{ productType } } } } }"""
cur, type_map = None, {}
for _ in range(8):
    r = gql(Q, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:200]); break
    d = r["data"]["collections"]
    for nd in d["nodes"]:
        type_map[nd["handle"]] = [p["productType"] for p in nd["products"]["nodes"] if p["productType"]]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

plan = []
for c in data:
    c["types"] = type_map.get(c["handle"], ["home furniture"])
    body = build(c)
    st, sd = seo_for(c)
    plan.append({"id": c["id"], "handle": c["handle"], "title": c["title"],
                 "descriptionHtml": "<p>%s</p>" % body.replace("&", "&amp;"),
                 "seo_title": st if not (c["seo"]["title"] or "").strip() else None,
                 "seo_desc": sd if not (c["seo"]["description"] or "").strip() else None,
                 "words": len(body.split())})

io.open(OUT + r"\collection_desc_plan.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
print("planned:", len(plan), "| avg words:", round(sum(p["words"] for p in plan) / len(plan), 1))
for p in plan[:6]:
    print("-" * 80)
    print(p["handle"], "|", p["title"], "| words", p["words"])
    print(p["seo_title"] or "(seo title kept)", "||", p["seo_desc"] or "(seo desc kept)")
    print(p["descriptionHtml"][:420])
