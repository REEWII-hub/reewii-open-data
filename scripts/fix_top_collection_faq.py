# -*- utf-8 -*-
"""把头部集合页的「通用问答池」换成按类目定制的 5 问（写 collection.custom.faq_json）。

通用池的问题会出现「户外集合问 integrated lighting」这种错配，AI 引擎读到会降低可信度。
本脚本按内容组（家具 / 卧室家具 / 灯 / 装饰 / 卧室 / 餐厨）分别写一套，同组集合复用同一套问答。
"""
import argparse
import io
import json
import os
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

Q_IDS = """query($q:String!){ collections(first:1, query:$q){ nodes{ id handle title productsCount{ count } } } }"""
M = """mutation($metafields:[MetafieldsSetInput!]!){
  metafieldsSet(metafields:$metafields){ metafields{ key } userErrors{ field message } } }"""

GROUPS = {
 "furniture": {
  "handles": ["furniture"],
  "faq": [
   {"q": "What kinds of furniture does this collection cover?",
    "a": "Seating, tables, storage, beds and mattresses &mdash; the whole catalog in one place. Each product page states the assembled dimensions, and every size decision we publish (25 tables, 287 rows) is open at <a href=\"/pages/open-data\">ReeWii Open Data</a> under CC BY 4.0 if you want the numbers as a spreadsheet."},
   {"q": "How do I check a piece will physically fit before ordering?",
    "a": "Measure three things: the doorway the piece has to pass through, the walkway it will sit beside, and the ceiling height if it is tall. Doorways usually decide it &mdash; a 32 in door will not take a 36 in-wide box unless the box is opened outside. See the <a href=\"/pages/doorway-stair-clearance\">doorway and stair clearance guide</a> and the <a href=\"/pages/furniture-clearance-dimensions\">walkway chart</a>."},
   {"q": "Do you deliver large furniture to apartments and upper floors?",
    "a": "Yes. All US orders ship free with no minimum, from El Monte, California, with 1&ndash;3 days handling and 3&ndash;7 days in transit. Large items go out by appointment through our local delivery partners, who call to schedule, and there are three delivery tiers depending on the piece and the address."},
   {"q": "Is furniture shipped assembled, and how many boxes arrive?",
    "a": "Most casegoods and beds arrive flat-packed in one to three boxes with hardware and instructions; upholstery ships assembled. The number of boxes and the assembly note are on each product page. Anything larger than a queen bed is a two-person assembly job."},
   {"q": "What if the wood or fabric looks different from the photo?",
    "a": "Wood grain, stain and fabric dye vary by production lot, and screens shift color. For a large set, ask us for a photo of the current lot before you commit &mdash; we would rather send a photo than a return. Unused items in original packaging can go back within 30 days of delivery."}
  ]},
 "bedroom-furniture": {
  "handles": ["bedroom-furniture"],
  "faq": [
   {"q": "What is included in the bedroom furniture collection?",
    "a": "Beds and bed frames, dressers, nightstands, vanities, wardrobes and storage benches. Bed frames are listed by size, and casegoods by width, so you can filter to what fits the wall rather than browsing by photo."},
   {"q": "What bed size actually fits my bedroom?",
    "a": "A queen (60 x 80 in mattress) is the default for a 10 x 12 ft room; a king needs about 12 x 12 ft to keep walkways. Leave 24 in of clear floor at the foot of the bed, and 24&ndash;30 in beside it if you want to make the bed comfortably. Sizes and clearances are in the <a href=\"/pages/mattress-sizes\">mattress and bed size guide</a> and <a href=\"/pages/bedroom-circulation\">bedroom circulation guide</a>."},
   {"q": "How tall should the nightstand be?",
    "a": "The nightstand top should land within about 2 in of the top of the mattress, so a glass of water is reachable without sitting up. With a 24 in mattress-plus-frame height that means 22&ndash;26 in tall, and 15&ndash;18 in deep is enough for a lamp and a book. Full table: <a href=\"/pages/nightstand-height\">nightstand height guide</a>."},
   {"q": "How much room does a dresser need in front of it?",
    "a": "Plan 36 in of clear floor so drawers open and a person can stand; 30 in is the minimum and feels tight. If the dresser faces the bed, that space doubles as the walkway, so measure both together &mdash; numbers are in the <a href=\"/pages/dresser-clearance\">dresser clearance guide</a>."},
   {"q": "How many boxes does a bed or dresser arrive in?",
    "a": "Typically one to three, flat-packed with hardware and instructions; headboards and rails often ship separately. Every US order ships free with no minimum, and large pieces are delivered by appointment with our local partners. Check the product page for the exact box count before you plan help for assembly."}
  ]},
 "lighting": {
  "handles": ["lighting", "shop-lighting"],
  "faq": [
   {"q": "What kinds of lighting does this collection cover?",
    "a": "Ceiling and flush mounts, pendants and chandeliers, floor and table lamps, wall sconces and outdoor fixtures. Each listing notes whether it is hardwired or plug-in, the bulb base, and the maximum wattage, because those three decide whether a fixture works in your room."},
   {"q": "How high should a pendant hang over a dining table?",
    "a": "30&ndash;36 in from the bottom of the fixture to the tabletop on an 8 ft ceiling, and 6&ndash;12 in above seated eye level. Center it on the table rather than on the room so it reads correctly from the doorway. Heights by fixture type are in the <a href=\"/pages/lighting-placement\">lighting placement guide</a>."},
   {"q": "How high should a floor or table lamp shade sit?",
    "a": "The bottom of the shade at 40&ndash;46 in from the floor puts the light below eye level when you are seated, which is what makes a lamp comfortable to read by. A lamp that shines into your eyes from across the room is either too tall or unshaded."},
   {"q": "Which bulb do I need, and can I use LED?",
    "a": "Most of our fixtures take E26 medium-base bulbs, with some small pendants and sconces on E12 candelabra. LED is fine in every fixture we sell &mdash; match the maximum wattage on the listing, and choose 2700K for living areas and 3000K for task lighting."},
   {"q": "Are these fixtures dimmable, and can any be used outdoors?",
    "a": "Dimmability depends on the bulb and the switch, not just the fixture: use a dimmable LED with a compatible dimmer, and check the listing for a recommended dimmer type. Outdoor-rated pieces are labeled damp or wet location, and wall sconces and post lights are the usual exterior choices."}
  ]},
 "decor": {
  "handles": ["home-decor-shop", "decor-1", "home-decor"],
  "faq": [
   {"q": "What is in the decor collection?",
    "a": "Mirrors, wall art and frames, vases and bowls, candles and holders, clocks, textiles such as cushions and throws, and seasonal pieces. Everything here is sized to work with the furniture collections rather than as standalone objects."},
   {"q": "How high should wall art hang?",
    "a": "Center the piece at 57&ndash;60 in from the floor &mdash; average eye level &mdash; and 6&ndash;8 in above the back of a sofa if it hangs over one. Above a console or a dresser, leave 6&ndash;10 in between the top of the furniture and the bottom of the frame. Table: <a href=\"/pages/wall-art-hanging-height\">wall art hanging guide</a>."},
   {"q": "What size mirror works over a dresser or vanity?",
    "a": "Roughly two thirds the width of the piece below it, and hung so the bottom edge sits 6&ndash;8 in above the top. In a bathroom, check the clearance you need at the sink &mdash; the numbers are in the <a href=\"/pages/bathroom-vanity-clearance\">vanity clearance guide</a>."},
   {"q": "Do decor items ship together with furniture?",
    "a": "They often ship separately, because small decor goes by parcel carrier while furniture goes by appointment delivery. All US orders ship free with no minimum, so a split shipment costs you nothing extra &mdash; the tracking emails simply arrive at different times."},
   {"q": "What do I do if a fragile decor item arrives damaged?",
    "a": "Photograph the box and the piece before unpacking further, then email the photos through the <a href=\"/pages/contact\">contact page</a> within 7 days of delivery so we can replace or refund it. Unused items can also be returned within 30 days of delivery under the standard return policy."}
  ]},
 "bedroom": {
  "handles": ["bedroom", "shop-bedroom"],
  "faq": [
   {"q": "What does the bedroom collection include?",
    "a": "Beds, frames, dressers, nightstands, vanities and wardrobes plus the textiles and lighting that finish the room. The furniture lives in <a href=\"/collections/bedroom-furniture\">Bedroom Furniture</a> if you want to shop by piece type instead."},
   {"q": "What rug size goes under a bed?",
    "a": "An 8 x 10 ft rug under a queen leaves 18&ndash;24 in showing past the foot of the bed and reaches under the nightstands; a 5 x 8 ft works only as a bedside runner on a narrow floor. Placing the bed two thirds onto the rug is the standard that keeps the room looking intentional &mdash; see the <a href=\"/pages/rug-sizes\">rug size guide</a>."},
   {"q": "How thick a mattress fits these bed frames?",
    "a": "Most frames we sell take a mattress up to 12 in thick without the headboard looking short; above 14 in, check the frame's rail height on the product page. Mattress and frame heights by size are in the <a href=\"/pages/mattress-sizes\">mattress size guide</a>."},
   {"q": "How much clearance does a closet or wardrobe need?",
    "a": "A hinged door needs 30&ndash;36 in of clear floor to open and to stand at; sliding doors need 24 in to walk past. Inside, a 24 in hanging depth is the minimum for adult clothing. Numbers are in the <a href=\"/pages/closet-aisle\">closet aisle guide</a> and <a href=\"/pages/closet-depth-sizes\">closet depth guide</a>."},
   {"q": "How many wood tones should a bedroom use?",
    "a": "Two, at most three if one is a small accent. A bedroom reads calm when the bed, nightstands and dresser share a stain or a family of stains; mixing four wood tones is what makes a room feel assembled from leftovers. If you already own a warm-toned piece, put it against the wall rather than beside the bed."}
  ]},
 "dining-kitchen": {
  "handles": ["dining-kitchen"],
  "faq": [
   {"q": "What is in the dining and kitchen collection?",
    "a": "Dining tables, dining chairs and benches, sideboards and buffets, bar and counter stools, and kitchen storage. Seat counts and table dimensions are stated on each listing, so you can filter by how many people actually eat at the table."},
   {"q": "How many people fit at a dining table?",
    "a": "Allow 24 in of table edge per person: 4 seats at a 36&ndash;42 in round or 48 in rectangle, 6 at 60&ndash;72 in, 8 at 84&ndash;96 in. Squeezing to 20 in per person works for occasional guests but not for nightly family dinners. Table-by-table numbers: <a href=\"/pages/dining-table-sizes\">dining table size guide</a>."},
   {"q": "How much space do I need behind the dining chairs?",
    "a": "36 in from the table edge to the nearest wall or sideboard lets a chair push back and a person walk behind it; 30 in works if people slide out sideways, and 24 in is enough on a bench side. See the <a href=\"/pages/dining-chair-pullout\">chair pull-out guide</a>."},
   {"q": "What stool height do I need for my counter or island?",
    "a": "Counter-height surfaces (about 36 in) take 24&ndash;26 in stools; standard bar height (42 in) takes 28&ndash;30 in stools. Leave 10&ndash;12 in between the seat top and the underside of the counter for legroom, and 24&ndash;30 in of clear floor behind the stool. Heights are in the <a href=\"/pages/bar-stool-height\">bar stool height guide</a>."},
   {"q": "What rug size fits under a dining table?",
    "a": "The rug should extend at least 24 in past the table edge on every side so chairs stay on it when pulled out: roughly 8 x 10 ft for a 60 x 36 in table and 9 x 12 ft for a 72 in table. Sizing table: <a href=\"/pages/rug-sizes\">rug size guide</a>."}
  ]},
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    mfs = []
    for gname, g in GROUPS.items():
        for h in g["handles"]:
            nodes = gql(Q_IDS, {"q": "handle:" + h})["collections"]["nodes"]
            if not nodes:
                print("  %-22s 找不到集合，跳过" % h)
                continue
            r = nodes[0]
            mfs.append({"ownerId": r["id"], "namespace": "custom", "key": "faq_json",
                        "type": "json", "value": json.dumps(g["faq"], ensure_ascii=False)})
            print("  %-22s %-16s products=%s %d 问" % (h, gname, (r.get("productsCount") or {}).get("count"), len(g["faq"])))
    print("待写:", len(mfs))
    if not a.apply:
        print("[dry-run] 加 --apply 真写")
        return
    for i in range(0, len(mfs), 20):
        r = gql(M, {"metafields": mfs[i:i + 20]})["metafieldsSet"]
        print("  batch %d userErrors: %s" % (i // 20 + 1, r["userErrors"]))


if __name__ == "__main__":
    main()
