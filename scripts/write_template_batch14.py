# -*- coding: utf-8 -*-
"""Batch 14: 12 more template-body collections (+1 title fix, +1 duplicate pair logged)."""
import io, json, re, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


COPY = {
"ornaments-ball": """<p>Ball ornaments by count, not by box. Sets run from a 30-count of 1.18-inch copper, black and champagne gold balls up to a 100-count tree decoration pack, plus six-pack lighted balls with concealed LED wire, hand-blown glass balls, 18-piece iridescent sets in four sizes, 16-piece clear fillable balls at 2.36 inches and 40-count shatterproof Halloween colours. Two rules: buy counts of 60 or more for a full six-foot tree, and keep glass on upper branches where nothing swings into it.</p>""",

"bathroom-storage": """<p>Cabinets for the wall above and the corner beside the sink. Offerings include a 35x28 inch surface-mount medicine cabinet, farmhouse wall cabinets with sliding barn doors at 15.8 and 18.9 inches wide with a towel rack, a 24-inch moulded cabinet with floral doors, a pedestal-sink cabinet at 23.6 by 11.8 by 23.6 inches in espresso, six-tier over-the-toilet shelves with a side rack, and a double-lock 18x10x30 inch locking cabinet. Wall cabinets need studs. Measure the mirror first: a medicine cabinet deeper than the mirror's projection will foul a swinging door.</p>""",

"picture-and-display-lights": """<p>Rechargeable picture lights and mini spots, no wiring. The range includes reversible gallery lights in three-packs at 4,400mAh, 16 and 23.6 inch bars rated true-to-life colour, an 8,000mAh 24-inch bar with remote, magnetic no-drill insert lights, a 5.4-inch touch version with memory, 12-piece RGB mini LEDs at 0.39 inches for dollhouses and crafts, and 10-piece battery spotlights with spare cells. Mount height matters more than brightness: sit the bar 2 to 4 inches above the frame top and angle down 30 degrees to avoid glare on glass.</p>""",

"wearable-blankets-kids": """<p>Oversized hooded blankets sized for two age bands: toddler 2 to 6 and kids 6 to 13. All are plush or sherpa with a front pocket and a hood, in prints from dachshund and daisy to pizza and chips, ice cream, doughnut and milky tea. Sizing is generous by design, so a 6-year-old can wear the 6-13 size without it dragging, but check the sleeve opening before buying for a smaller child. Machine wash cold and tumble low: high heat mats the sherpa pile and it never recovers.</p>""",

"lighting-bulbs-and-accessories": """<p>The parts that keep string lights and lamps running. Stock covers 24V 1.5A 36W and 24V 2.5A 60W supplies for 99-foot Govee runs, 15W Class 2 LED transformers, 10-inch antique brass lamp harps, wireless remote outlets, E26 flame bulbs with four modes, 15W C7 E12 wax-warmer bulbs in 15-packs, six-foot salt-lamp cords with dimmers, 60 adhesive cable clips, a SP630E Bluetooth controller, and 12-inch fan pull chains. Match voltage and barrel size before ordering a supply: a 24V adapter on a 12V strand burns the first section out.</p>""",

"wreaths-garlands-and-swags-swag": """<p>Teardrop swags for doors, windows and kitchen cabinets. Most sets come in pairs, from 24-inch swags with red velvet bows to 28-inch cedar and pine with bow and bells, 31.5-inch, 35-inch and 36-inch Norfolk pine versions, several pre-lit with LED or app-controlled lights, plus a 30-inch fall swag with pumpkin, maple leaf and 35 fairy lights and four-piece cabinet swags. Hang by the loop, not the tips. Outdoors, keep the plug and controller under cover, since real-touch pine sheds water into the socket.</p>""",

"bath-pillows": """<p>Tub cushions that stay put. The group runs from a 52x17 inch full-body pillow and 5D air-mesh versions with lumbar support to 4D quick-dry mesh with six suction cups, adjustable silicone pillows and a bath-seat cushion. There is also a rubber shampoo-bowl neck rest for salon sinks. Suction only holds on smooth, wet, clean tile; textured or matte tubs need the strap style. Rinse and hang after every bath, because mesh that dries flat against the tub grows mildew within a week.</p>""",

"platform-beds-king": """<p>King and California king platform beds, no box spring required. The range includes a graphite grey upholstered bed on solid wood rails, the Flora with an upholstered panel headboard and gold trim, sleigh and panel beds with footboard storage, the Donald mid-century grey velvet king, the Alpine puffy in burnt orange performance velvet, a glam white bed with LED-lit storage footboard and the Roman curved-headboard bed in olive. Check the slat gap: more than 3 inches between slats lets a foam mattress sag.</p>""",

"office-storage-light": """<p>Storage and clips for holiday light runs. Kits include a holiday light organizer in black, three-piece large light boxes, four-piece 8.1-inch extension-cord organizers, 50 or 120-piece adhesive mini clips, 150-piece half-inch rope-light clips with screws, 100-piece self-locking strip clips for 12 to 15mm tape, deck-railing clips for glass rail, no-glow C9 caps and Govee-compatible screw clips. Reel each strand onto the holder as you take it down; tangles cost more time in November than the holder costs now.</p>""",

"candleholders-and-lanterns-candlestick": """<p>Taper holders in metal, glass and resin. Sets of three and six in matte black, brass gold and cast iron, single 8-inch candelabras, 24-piece gold vintage sets for event tables, 2.75-inch weighted-base holders at 8.66 inches tall, 12-piece bent-glass bobeches for corner protection, a nutcracker pair and rustic resin holders at 4.7 and 6.1 inches. Taper diameter is the usual failure point: standard tapers are 7/8 inch, and a 3/4-inch candle will lean in a loose cup. Use a bit of wax or a cup insert.</p>""",

"string-and-led-strip-lights-solar": """<p>Solar-powered string and rope lights, mostly two- and four-packs. Configurations include 80-foot 240-LED fairy lights in blue, red and warm white, 104-foot 320-LED four-packs, 72-foot 200-LED rope lights, 39-foot 100-LED rope and fairy sets in white, multicolour and orange-purple Halloween runs, all IP65 rated with a rechargeable battery and auto timer. Panel placement decides runtime: six hours of direct sun is the difference between all night and three hours. Run the panel cable toward the sun, not the shade side of the tree.</p>""",

"pillow-inserts": """<p>Inserts sized to the cover, not the sofa. Stock covers 12x20 lumbar, 14x36 bench, 16x16 four-packs, 18x18 in pairs and four-packs including an outdoor version, 20x20 goose feather down with a down-proof cover, and 22x22 hypoallergenic down-alternative fills. Rule of thumb: an insert one to two inches larger than the cover fills the corners. Feather gives the karate-chop look, polyester holds a firmer shape, and outdoor inserts need the synthetic fill.</p>""",
}

TITLE_FIX = {"office-storage-light": "Holiday Light Storage | ReeWii"}

H = "query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml seo{title} } }"
UPD = """mutation($input:CollectionInput!){ collectionUpdate(input:$input){
  collection{ id handle descriptionHtml } userErrors{field message} } }"""
MF = """mutation($m:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }"""


def words(html):
    return len(re.sub(r"<[^>]+>", " ", html).split())


plan, ok, err = [], 0, 0
for h, html in COPY.items():
    c = gql(H, {"h": h})["data"]["collectionByHandle"]
    if not c:
        print("  MISSING", h); err += 1; continue
    if h in TITLE_FIX:
        r = gql(MF, {"m": [{"ownerId": c["id"], "namespace": "global", "key": "title_tag",
                            "type": "single_line_text_field", "value": TITLE_FIX[h]}]})
        ue = r["data"]["metafieldsSet"]["userErrors"]
        print("  title", h, "->", TITLE_FIX[h], "OK" if not ue else json.dumps(ue)[:120])
    r = gql(UPD, {"input": {"id": c["id"], "descriptionHtml": html}})
    ue = r["data"]["collectionUpdate"]["userErrors"]
    if ue:
        print("  UPD-FAIL", h, json.dumps(ue)[:120]); err += 1; continue
    got = (r["data"]["collectionUpdate"]["collection"] or {}).get("descriptionHtml", "")
    if got.strip() != html.strip():
        print("  READBACK-DIFF", h, len(got), len(html)); err += 1
    else:
        ok += 1
    plan.append({"handle": h, "id": c["id"], "words": words(html),
                 "old_words": len(re.sub(r"<[^>]+>", " ", c["descriptionHtml"] or "").split()),
                 "descriptionHtml": html})
    time.sleep(0.3)

print("written:", ok, "errors:", err)
for p in plan:
    print("   %-46s %3d words (template was %3d)" % (p["handle"], p["words"], p["old_words"]))
io.open(BASE + r"\dist\template_rewrite_plan14.json", "w", encoding="utf-8").write(
    json.dumps(plan, ensure_ascii=False, indent=1))
