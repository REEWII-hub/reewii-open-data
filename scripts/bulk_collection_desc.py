# -*- coding: utf-8 -*-
"""计划 v2：为 descriptionHtml 过短的集合补差异化正文（含 2 条内链）+ 收紧 meta description。"""
import io, json, os, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
cols = json.load(io.open(os.path.join(ROOT, "dist", "_collections_dump.json"), encoding="utf-8"))

PAGE = {
    "lighting": ("lighting-placement", "Lighting Placement Heights"),
    "seating": ("sofa-sizes", "Sofa Seat Count & Room Fit"),
    "tables": ("coffee-table-sizes", "Coffee Table Size & Room Fit"),
    "bedding": ("mattress-sizes", "Mattress Sizes & Room Fit"),
    "bedroom": ("bedroom-circulation", "Bedroom Circulation"),
    "storage": ("furniture-clearance-dimensions", "Furniture Clearance & Dimension"),
    "closet": ("closet-depth-sizes", "Wardrobe & Closet Depth"),
    "kitchen": ("kitchen-island-aisle-width", "Kitchen Island Aisle Width"),
    "dining": ("dining-table-sizes", "Dining Table Seats & Room Fit"),
    "bathroom": ("bathroom-vanity-clearance", "Bathroom Vanity Clearance"),
    "office": ("desk-chair-clearance", "Desk & Chair Clearance"),
    "rug": ("rug-sizes", "Rug Size & Room Fit"),
    "wall": ("wall-art-hanging-height", "Wall Art Hanging Height"),
    "tv": ("tv-size-viewing-distance", "TV Size & Viewing Distance"),
    "outdoor": ("furniture-clearance-dimensions", "Furniture Clearance & Dimension"),
    "decor": ("open-data", "ReeWii Open Data"),
}
# handle 关键词 -> 介词短语（保证冠词正确）
ROOM = [("bedroom", "in a bedroom"), ("living", "in a living room"), ("dining", "in a dining room"),
        ("kitchen", "in a kitchen"), ("office", "in a home office"), ("bath", "in a bathroom"),
        ("patio", "on a patio"), ("garden", "in a garden"), ("outdoor", "in an outdoor space"),
        ("entryway", "in an entryway"), ("hallway", "in a hallway"), ("nursery", "in a nursery"),
        ("kids", "in a kids room"), ("laundry", "in a laundry room"), ("garage", "in a garage"),
        ("closet", "in a closet"), ("default", "in a room")]
FAM = [("light", "lighting"), ("lamp", "lighting"), ("sconce", "lighting"), ("pendant", "lighting"),
       ("chandelier", "lighting"), ("sofa", "seating"), ("chair", "seating"), ("seating", "seating"),
       ("stool", "seating"), ("bench", "seating"), ("table", "tables"), ("desk", "office"),
       ("mattress", "bedding"), ("bedding", "bedding"), ("bed", "bedding"), ("dresser", "bedroom"),
       ("nightstand", "bedroom"), ("wardrobe", "closet"), ("storage", "storage"), ("shelf", "storage"),
       ("cabinet", "storage"), ("kitchen", "kitchen"), ("cookware", "kitchen"), ("bath", "bathroom"),
       ("vanity", "bathroom"), ("rug", "rug"), ("curtain", "wall"), ("mirror", "wall"), ("wall-art", "wall"),
       ("tv", "tv"), ("outdoor", "outdoor"), ("patio", "outdoor"), ("garden", "outdoor"), ("plant", "decor"),
       ("vase", "decor"), ("candle", "decor"), ("decor", "decor")]
MATERIAL = {"velvet": "velvet", "leather": "leather", "fabric": "upholstered fabric", "wood": "wood",
            "oak": "oak", "walnut": "walnut", "metal": "metal", "iron": "iron", "rattan": "rattan",
            "wicker": "wicker", "glass": "glass", "marble": "marble", "ceramic": "ceramic", "linen": "linen",
            "cotton": "cotton", "wool": "wool", "boucle": "boucle", "acrylic": "acrylic", "bamboo": "bamboo",
            "faux": "faux", "suede": "suede", "linen-blend": "linen blend", "sherpa": "sherpa"}
COLOR = {"black": "black", "white": "white", "grey": "grey", "gray": "grey", "brown": "brown", "beige": "beige",
         "navy": "navy", "green": "green", "blue": "blue", "pink": "pink", "red": "red", "gold": "gold",
         "brass": "brass", "cream": "cream", "ivory": "ivory", "grey-blue": "grey blue"}

EXCL = set("big-sale on-sale-now sale new-in other w5281-product office-storage-wreath "
           "accessories-装饰 other-everything-else top-deals featured-deals decor-accents-cat2".split())
OPEN = [
    "{n} pieces, listed so the size question is settled before the style question.",
    "{n} pieces, arranged by the dimension people ask about first.",
    "{n} pieces, each described by width, depth and height rather than adjectives.",
    "{n} pieces with measurements in the listing, not in a PDF.",
    "{n} pieces. Dimensions and the space each one needs are written on every listing.",
    "{n} choices built around one question at a time: what fits, then what matches.",
]
BODY = [
    "Fit notes say what the piece needs around it {room}, and where a doorway or stair turn becomes the real limit.",
    "Each listing gives the footprint plus the clearance to keep free {room}, so a tape measure settles the choice.",
    "The listings carry footprint, seat or work height and the clearance to leave open {room}.",
]
CLOSE = [
    "If a measurement decides it, the numbers behind these notes are open data:",
    "Every clearance figure here traces back to published open data:",
    "The guidance is sourced, not invented — open data backs each note:",
]
TAIL = [
    "inches first, centimetres in brackets, CC BY 4.0, citable DOI.",
    "inches with centimetres in brackets, released under CC BY 4.0 with a DOI you can cite.",
    "inches, centimetres in brackets, CC BY 4.0, DOI for citation.",
]
SIB = ["Comparing category boundaries? {a} covers the neighbouring set.",
       "Still narrowing down? {a} is the sibling category.",
       "The nearest category edge is {a}."]


def h(s, mod):
    x = 0
    for ch in s:
        x = (x * 131 + ord(ch)) % 1000003
    return x % mod


plan = []
for c in cols:
    hd = c["handle"]
    if hd in EXCL or len(c["desc"]) >= 400:
        continue
    room = next((r for k, r in ROOM if k in hd), "in a room")
    fam = next((r for k, r in FAM if k in hd), "decor")
    pg, pgt = PAGE.get(fam, ("open-data", "ReeWii Open Data"))
    toks = set(hd.split("-"))
    mats = [v for k, v in MATERIAL.items() if k in toks]
    colrs = [v for k, v in COLOR.items() if k in toks]
    sib = max((x for x in cols if x["handle"] != hd and any(k in x["handle"] for k in hd.split("-")[:2])
               and x["count"] > 2), key=lambda x: x["count"], default=None)
    if sib is None:
        sib = max((x for x in cols if x["handle"] != hd and x["count"] > 2), key=lambda x: x["count"])
    t, n = c["title"], c["count"]
    s1 = OPEN[h(hd, len(OPEN))].format(n=n)
    s2 = BODY[h(hd, len(BODY))].format(room=room)
    extra = ""
    if mats or colrs:
        bits = []
        if mats:
            bits.append(mats[0])
        if colrs:
            bits.append("%s finish" % colrs[0])
        extra = " %s is named in each listing, with the exact variant that ships." % \
                " and ".join(bits).capitalize()
    s3 = CLOSE[h(hd, len(CLOSE))]
    tail = TAIL[h(hd, len(TAIL))]
    s4 = SIB[h(hd, len(SIB))].format(a='<a href="/collections/%s">%s</a>' % (sib["handle"], sib["title"]))
    html = ('<p><strong>%s</strong> — %s %s%s</p> <p>%s <a href="/pages/%s">%s</a> publishes the figures in %s '
            '%s</p>' % (t, s1, s2, extra, s3, pg, pgt, tail, s4))
    meta = ("%s: %d pieces, each with width, depth and height plus the clearance it needs. "
            "Figures sourced from ReeWii open data." % (t, n))
    if len(meta) > 158:
        meta = ("%s: %d pieces with dimensions and clearance listed. Figures sourced from ReeWii open data."
                % (t, n))
    if len(meta) > 158:
        meta = ("%s: %d pieces, dimensions and clearance listed. Data-sourced fit notes." % (t, n))
    plan.append({"handle": hd, "title": t, "old_len": len(c["desc"]), "count": n, "html": html,
                 "html_len": len(html), "sibling": sib["handle"], "page": pg,
                 "meta": meta, "meta_len": len(meta)})

json.dump(plan, io.open(os.path.join(ROOT, "dist", "_coll_desc_plan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("plan:", len(plan), "| unique html:", len({p["html"] for p in plan}))
print("html len min/avg/max:", min(p["html_len"] for p in plan), sum(p["html_len"] for p in plan) // len(plan),
      max(p["html_len"] for p in plan))
print("meta len min/max:", min(p["meta_len"] for p in plan), max(p["meta_len"] for p in plan))
import re
for p in plan[:4]:
    print("\n---", p["handle"], p["count"], "old", p["old_len"])
    print(re.sub(r"<[^>]+>", "", p["html"]))
    print("META:", p["meta"])
