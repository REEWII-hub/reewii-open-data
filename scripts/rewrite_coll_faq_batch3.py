# -*- utf-8 -*-
"""Batch 3: category-specific FAQs for the most-shopped leaf collections."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

FAQ = {}

FAQ["sectionals"] = [
    ("How deep is a sectional, front to back?",
     "36 to 40 in per seating row, and a chaise or corner module adds depth on one side. Measure the corner piece separately: it is usually the widest single box you have to get through a door."),
    ("Will a sectional fit through a 32 in door?",
     "Only as separate pieces. A 36 in deep module needs a 36 in clear opening, so a 31.5 in door blocks it until the arms come off or the corner is unbolted."),
    ("How much floor space for an L-shaped sectional?",
     "A 110 x 84 in footprint plus 36 in of walkway in front and 18 in in front of the seats for a coffee table. That is roughly a 12 x 10 ft zone before the rest of the room counts."),
    ("Left-facing or right-facing — how do I choose?",
     "Put the chaise on the side away from the room's main walkway, so it does not become the thing people climb over. Facing is decided by the wall, not the catalogue photo."),
    ("What rug size under a sectional?",
     "8 x 10 ft for an L under 110 in on the long side, 9 x 12 for anything larger. The rug should reach past the chaise and under the front legs of both runs."),
    ("Can a sectional be used in a narrow room?",
     "Yes if the short run is 60 to 72 in and the room is at least 10 ft wide, so the 36 in walkway survives. Below 9 ft the chaise blocks the only path."),
]

FAQ["loveseats"] = [
    ("How wide is a loveseat?",
     "58 to 64 in for two seats, which is 14 to 20 in narrower than a standard three-seat sofa. It fits a 7 to 8 ft wall with 12 in either side."),
    ("Loveseat or two armchairs?",
     "A loveseat seats two together and takes one footprint; two chairs seat two with a table between and take about 30 in more width. Small rooms usually favour the chairs because they can split."),
    ("How deep does a loveseat need to be?",
     "32 to 36 in, matching a sofa. Anything under 30 in is a settee and sits like a bench rather than a sofa."),
    ("Will a loveseat fit through a 30 in door?",
     "Usually yes carried on its end: 32 to 36 in depth against a 29.5 in clear opening fails, but the 58 to 64 in width turned upright still fails. Remove the arms and it clears."),
    ("What rug size for a loveseat?",
     "5 x 8 ft, with 18 in of rug in front of the seats and the front legs on the rug. A 6 x 9 works if the loveseat sits beside a chair."),
    ("Where does a loveseat work best?",
     "A den, a bedroom foot-of-bed corner, or the short wall of a living room where a full sofa would crowd the walkway."),
]

FAQ["ottomans"] = [
    ("What height should an ottoman be?",
     "Seat height 17 to 19 in when used as a footrest or extra seat, level with the sofa seat. A coffee-table ottoman sits 15 to 17 in, low enough to put a tray on."),
    ("How much clearance around an ottoman?",
     "16 to 18 in from the sofa seat and 36 in of walkway on the open side. An ottoman in the middle of a room becomes a trip hazard without the walkway."),
    ("Can an ottoman store things?",
     "Yes, 12 to 16 in of internal depth holds blankets and games. Storage ottomans need a lid that stays open, which is the part that fails on cheap hinges."),
    ("Leather or fabric ottoman?",
     "Fabric for a footrest used daily, leather or performance fabric if it doubles as a table. Anything pale and upholstered will show every shoe."),
    ("How big an ottoman for an 84 in sofa?",
     "36 to 48 in wide, at two-thirds the sofa length. Larger and it starts to read as a coffee table that lost its top."),
    ("Do ottomans work in a small room?",
     "Yes, as a dual-purpose seat and footrest — but only if it can tuck under a console or move aside. Fixed in the centre of a 10 ft room it just shrinks the walkway."),
]

FAQ["benches"] = [
    ("What seat height should a bench have?",
     "17 to 19 in for sitting at a table or tying shoes, 15 to 17 in for a bed-end bench. The number matters more than the style: 2 in wrong and it stops being used."),
    ("How deep should a dining bench be?",
     "15 to 17 in of seat depth, narrower than a chair so it tucks under the table. Deeper benches push diners away from the edge."),
    ("How long a bench for a 72 in table?",
     "60 to 66 in, so two people sit comfortably and the bench slides under. A bench as long as the table catches knees at the ends."),
    ("How much space behind a bench?",
     "30 in to stand up, 36 in to walk behind. Benches look space-saving and then need the same pull-out as chairs."),
    ("Bench at the foot of a bed: what clearance?",
     "24 in between the bench and the bed so the bench can be used, and 30 in to the wall. Tighter and it becomes a place to stack laundry."),
    ("Upholstered or wood bench?",
     "Upholstered for an entry or bed end where people sit; wood for dining, where a cushion catches crumbs. Either way, check the weight rating for two adults — 250 lb is the usual minimum."),
]

FAQ["nightstands"] = [
    ("How tall should a nightstand be?",
     "Within 2 in of the mattress top, usually 24 to 28 in for a bed on a 10 to 12 in frame. Taller and the lamp sits above eye level when you are lying down."),
    ("How wide a nightstand fits beside a queen?",
     "18 to 24 in wide, leaving 12 in or more from the wall. Two 24 in nightstands plus a 60 in bed needs 108 in of wall, which is more than many spare rooms have."),
    ("What depth should a nightstand have?",
     "16 to 18 in. Deeper than 20 in and it blocks the top drawer of a bedside chest or the closet door."),
    ("Do I need two nightstands?",
     "One is fine in a small room; two make the bed read as symmetrical in a main bedroom. If the room has a 30 in aisle on one side only, put the single nightstand on the aisle side."),
    ("Nightstand with charging: what to look for?",
     "Outlets or USB on the back, and a top surface at least 16 in deep for a lamp plus a phone. Cords should route behind, not across the top."),
    ("How much clearance above a nightstand?",
     "12 in above the top if a lamp sits there, more if you read standing. Under 8 in and the lamp shade meets the wall."),
]

FAQ["bedroom-sets"] = [
    ("What comes in a bedroom set?",
     "Usually bed, one or two nightstands, dresser and mirror; some add a chest or bench. Check the piece list, because the same name covers four-piece and six-piece configurations."),
    ("How much wall space does a queen bedroom set need?",
     "Roughly 108 in for bed plus two nightstands, and 60 in for a dresser plus 36 in of drawer clearance opposite it. That is why a 10 x 10 room cannot take a full six-piece set."),
    ("King or queen set for a 12 x 12 room?",
     "Queen leaves 30 in aisles on both sides; king leaves about 20 in, which is below the working minimum. In a 12 x 12, queen is the set that still lets a dresser open."),
    ("Do sets match in finish only or in scale too?",
     "Both matter: a tall chest beside a low bed reads as two purchases. Pick a set whose tallest piece is at least 12 in under the ceiling and whose dresser is wider than the nightstands combined."),
    ("How long does assembly take for a bedroom set?",
     "Two people, two to four hours for a bed, two nightstands and a dresser. Beds with slats and centre rails take the longest."),
    ("Can I buy pieces separately later?",
     "Yes — note the collection or finish name now, because matching a finish two years later is harder than matching a shape. Finish codes are the thing that disappears."),
]

FAQ["dining-tables"] = [
    ("How many people fit at a 72 in table?",
     "Six comfortably at 24 in of edge each, eight tight. A 72 in rectangular table is the standard six-seat size in a US dining room."),
    ("How much room does a dining table need in the room?",
     "Table plus 36 in on each side for chair pull-out and walk-behind. A 72 in table therefore wants 144 in of room length, which is why 10 ft rooms feel tight with six seats."),
    ("What table shape for a square room?",
     "Round up to 60 in, because it uses the corners that a rectangle leaves empty. Rectangular works better when one long side sits against a wall."),
    ("What height should a dining table be?",
     "28 to 30 in, paired with a 17 to 19 in chair seat. A 30 in table with an 18 in chair leaves 12 in of lap space, which is the comfortable band."),
    ("Extendable or fixed table?",
     "Extendable if the room is under 12 ft and you host more than six twice a year; fixed if the table is used daily and leaves want to be tucked away. Leaves need storage space of their own."),
    ("How thick should a tabletop be?",
     "1 to 1.5 in for solid wood, 1.5 to 2 in for veneer over MDF with an edge band. Under 1 in and the top starts to flex under elbows."),
]

FAQ["dining-chairs"] = [
    ("What seat height for a dining chair?",
     "17 to 19 in from floor to seat with a 28 to 30 in table. The 12 in gap between seat and tabletop is what lets thighs clear the apron."),
    ("How wide should a dining chair be?",
     "18 to 20 in of seat width fits most adults; 22 in is generous. Wider chairs mean fewer per table, because each diner needs 24 in of table edge anyway."),
    ("How much space behind dining chairs?",
     "30 in to sit and stand, 36 in to walk behind a seated diner. The 36 in figure is what decides the room size, not the chair itself."),
    ("Upholstered or wooden dining chairs?",
     "Upholstered for long dinners, wood for daily use with children. A fabric seat 2 in thick is enough; thicker and the chair stops tucking under the table."),
    ("Can dining chairs double as accent chairs?",
     "Yes if the seat height matches the room they move to. A 19 in dining chair beside a 17 in sofa seat reads as the wrong chair, not a spare one."),
    ("How heavy should a dining chair be?",
     "12 to 20 lb is normal for wood, 20 to 30 lb for upholstered. Heavier chairs resist tipping but are harder to move for cleaning."),
]

FAQ["bar-stools"] = [
    ("What stool height for a 36 in counter?",
     "24 to 26 in, leaving 10 to 12 in between seat and counter. This is the counter-height stool, and it is the one most kitchens actually need."),
    ("What stool height for a 42 in bar?",
     "28 to 30 in. Bar-height stools at counter height leave people craning; counter stools at bar height put knees against the counter."),
    ("How much space per stool?",
     "24 in of counter length each, 26 to 30 in if the stools have arms. Three stools therefore need 72 to 90 in of island."),
    ("Backless or with a back?",
     "Backless tucks under and disappears; a low back is better for long sitting. A full back on a 42 in bar blocks the view across the counter."),
    ("How much footrest height matters?",
     "The footrest should sit 8 to 12 in below the seat so feet rest without dangling. It is the detail that decides whether a stool is comfortable for an hour."),
    ("Do stools need clearance behind them?",
     "36 in from the counter edge where someone sits, because a seated person takes about 36 in of depth. Against a wall, that figure becomes the aisle requirement."),
]

FAQ["bathroom"] = [
    ("How much space in front of a vanity?",
     "30 in from the vanity front to the opposite wall for standing, 36 in if the door swings into that space. Below 24 in the vanity becomes the room's obstacle."),
    ("What height should a bathroom vanity be?",
     "32 to 36 in to the counter, with 34 in the common comfort height. Standard 30 in vanities suit children and short users."),
    ("How wide a vanity for a small bathroom?",
     "24 to 30 in single-sink in a 5 x 8 ft bathroom, 48 in double in anything wider. Width plus door swing is the pair that has to fit."),
    ("How much room does a toilet need beside a vanity?",
     "15 in from the toilet centre to any side wall, and 21 in in front. Vanities placed closer are the reason bathrooms feel unusable rather than small."),
    ("What depth should a linen cabinet be?",
     "14 to 16 in inside a bathroom, enough for towels folded twice. Deeper cabinets take floor space that the door swing already wants."),
    ("Where does a bath mat go?",
     "A 20 x 32 in mat in front of the tub or shower, clear of the door swing. Larger mats in small bathrooms become the thing you trip on."),
]

FAQ["bedding"] = [
    ("What size sheets for a 14 in mattress?",
     "Standard sheets fit up to about 14 in; deeper mattresses need deep-pocket sets rated 15 to 18 in. The pocket depth, not the mattress name, is the number that matters."),
    ("How much does a comforter overhang?",
     "6 to 8 in on each side and 10 to 12 in at the foot, so a queen comforter measures about 90 x 90 in. Smaller and it looks like a blanket; larger and it drags."),
    ("Duvet insert or comforter?",
     "Duvet insert plus a cover gives you a washable top layer and a changeable look; a comforter is one piece and easier to make. Both need the same overhang numbers."),
    ("What thread count is actually better?",
     "200 to 400 in cotton is the useful band. Above 400 the number is usually multi-ply maths rather than finer yarn, and the hand feel stops improving."),
    ("How often should bedding be washed?",
     "Sheets weekly, duvet cover every two weeks, pillows quarterly. Hot water at 60 °C or the hottest setting the fabric allows is what removes dust mites."),
    ("What size pillow for a king bed?",
     "Two king 20 x 36 in pillows, or three standard 20 x 26 in across. King pillows need a 20 x 36 in sham to look intentional."),
]

FAQ["wall-decor"] = [
    ("How high should wall decor hang?",
     "Centre at 57 to 60 in from the floor, which is gallery height. Over furniture, keep 8 to 10 in between the piece and the top of what is below."),
    ("How wide should art be above a sofa?",
     "Two-thirds to three-quarters of the sofa width — 56 to 63 in total for an 84 in sofa, whether as one piece or a group."),
    ("How far apart should gallery frames be?",
     "2 to 3 in between frames, and treat the whole group as one shape centred at 57 to 60 in. Wider gaps split the group into separate objects."),
    ("What size art for a hallway?",
     "One piece per 4 to 5 ft of wall, hung at 57 in centre, or a row at the same height. Hallway art is read while walking, so height consistency beats size."),
    ("Can wall decor go above a bed?",
     "Yes, 8 to 12 in above the headboard, and no wider than the headboard. In a room with a ceiling fan, keep 30 in between the top of the frame and the blades."),
    ("How do I hang heavy wall decor safely?",
     "Into studs or with anchors rated for twice the weight. A 30 lb mirror on a single drywall plug is the most common wall failure in a home."),
]

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { id handle title } } }"""
M = """mutation($values: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $values) { userErrors { field message } } }"""

for handle, items in FAQ.items():
    n = gql(Q, {"q": "handle:" + handle})["collections"]["nodes"]
    if not n:
        print("%-16s MISSING" % handle); continue
    payload = json.dumps([{"q": q, "a": a} for q, a in items], ensure_ascii=False)
    r = gql(M, {"values": [{"ownerId": n[0]["id"], "namespace": "custom", "key": "faq_json", "type": "json", "value": payload}]})["metafieldsSet"]
    print("%-16s %-24s n=%d userErrors=%s" % (handle, n[0]["title"][:24], len(items), r["userErrors"]))
