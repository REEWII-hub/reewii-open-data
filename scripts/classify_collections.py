# -*- utf-8 -*-
"""集合归桶 v2：细化规则，把「other」压到最低，输出 dist/collections_buckets.json。"""
import json, re, collections, io

d = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_handles.json", encoding="utf-8"))

RULES = [
 ("christmas", r"christmas|xmas|advent|stocking|nativity|sleigh"),
 ("fall",      r"\bfall\b|fall-|thanksgiving|harvest|autumn"),
 ("party",     r"party|balloon|photobooth|banners?-and-streamers|streamers|headwear|costume|gift-wrap|gift-bag|bows-ribbons|backgrounds|new-year|birthday|festive"),
 ("halloween", r"halloween"),
 ("holiday",   r"holiday|wreath|garland|swag|ornament|tree-topper|tree-skirt|snow-globe|\bbells?-|gifts?-shop|seasonal-and-holiday"),
 ("bath",      r"\bbath|bathroom|shower|towel|toilet|soap|spa|laundry|hamper|trolleys?\b|pool-and-spa|pools-and-spa"),
 ("kitchen",   r"kitchen|cookware|bake|baking|\bmug|plate|cutlery|utensil|pantry|\bpot\b|\bpans?\b|mixers?|juicer|steamers?|tagine|griddle|fondue|canning|lids|ice-cream|ice-maker|espresso|lunch-box|air-fryer|blender|toaster|kettle|cooktop|dishwasher|iced-tea"),
 ("dining",    r"\bdining|bar-|wine|glassware|tableware|serveware|drinkware|bistro"),
 ("bedding",   r"\bbedding|comforter|duvet|\bsheets?|pillow-?case|blanket|quilt|bed-pillow|throw-pillow|pillow-|topper-and-protector|bed-pillows|wearable-blanket|weighted-blanket|electric-blanket|electric-throws"),
 ("bedroom-furn", r"\bbed-|beds\b|bedroom|headboard|dresser|nightstand|bunk|platform|wardrobe|armoire|mattress|crib|vanity|vanities|makeupvanit|nightstand"),
 ("seating",   r"sofa|couch|sectional|loveseat|chairs?\b|chair-|recliner|ottoman|bench|stool|seating|\bseat|accent-chair|bean-bag|chaise|slipcover|daybed|living-roomsets|living-room-sets"),
 ("lighting",  r"light|lamp|chandelier|pendant|sconce|\bled|lantern|string-light|ceiling-fan|bathroom-lighting|dining-room-lighting|spotlight"),
 ("outdoor",   r"outdoor|patio|garden|pool|porch|deck|yard|lawn|hose|grill|gazebo|canop|pergola|carport|umbrella|\btent|fence|privacy-screen|greenhouse|weed-barrier|trellis|camping|sun-lounger|courtyard|torch|tiki"),
 ("tables",    r"table|desk|sideboard|buffet|console|coffee|tv-stand|entertainment-furniture|media"),
 ("storage",   r"storage|cabinet|shelf|bookshelf|bookcase|closet|\brack|organi[sz]|shed|\bgarage|\bbin\b|drawer|etagere|safes?\b|trash|waste|room-divider|basket|chest|material-handling"),
 ("rug-textile", r"rug|curtain|textile|\bmat\b|mats|runner|cushion|tapestr|doormat|\bthrows?\b|floor-pillow|topper|bases-and-foundation"),
 ("decor",     r"decor|wall-|\bart\b|mirror|frame|vase|clock|floral|plant|planter|diffuser|fragrance|sculpture|statue|poster|print|wind-chime|figurine|snow-globe|dried|flower|flora|\brocks?\b|candle|jar-candle|topiar|fireplace|fire-pit|artificial-tree|spinner|tinsel|artificial-snow|water-fountain"),
 ("office",    r"office|commercial|exit-sign"),
 ("kids",      r"\bkid|baby|nursery|youth|toy|doll|plush|teen|sleeping-bag"),
 ("pet",       r"\bpet|cat-|dog-"),
 ("kitchen",   r"appliance|boiler|cake-ring|cookie|rolling-pin|meat-grinder|food-sanit|food-preparation"),
 ("style",     r"glam|traditional|modern\b|modern-|rustic|japandi|boho|industrial|farmhouse|shabby|french|minimalist|scandinavian|contemporary|mid-century|coastal|country"),
 ("general",   r"sale|new-in|new-arrivals|clearance|deals|swatch|refined-living|living-room|shop-|w5281|\bsets\b|furniture|everything|other|accessories|featured|on-sale|-1$|recreation|\btools|home-improvement|cleaning|travel|luggage|craft|jewelry|photo-album|game|smart-home"),
]

def bucket(h):
    for name, rx in RULES:
        if re.search(rx, h):
            return name
    return "other"

b = collections.Counter(); rows = []
for c in d:
    k = bucket(c["handle"]); b[k] += 1
    rows.append({"bucket": k, "handle": c["handle"], "title": c["title"],
                 "products": (c.get("productsCount") or {}).get("count") or 0})

for k, v in b.most_common():
    print("%-14s %4d" % (k, v))
oth = [r for r in rows if r["bucket"] == "other"]
print("\nother 合计", len(oth))
for r in oth:
    print("  %-50s %-6s %s" % (r["handle"], r["products"], r["title"][:45]))

json.dump(rows, io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\collections_buckets.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
