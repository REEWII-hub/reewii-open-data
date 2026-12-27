# -*- utf-8 -*-
"""Batch 4: category-specific FAQs for twelve more leaf collections."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

FAQ = {}

FAQ["kitchen-islands-carts"] = [
    ("How wide should a kitchen island be?",
     "24 to 36 in of worktop depth, and at least 42 in of aisle between the island and the counter run behind it. With stools on one side, plan 48 in on that side because a seated person takes about 36 in of depth."),
    ("How long can an island be before it becomes a wall?",
     "Anything over 96 in starts to split the kitchen into two rooms. Most islands read best at 60 to 84 in, with 36 in of open floor at each end so people can walk around it."),
    ("What height should an island counter be?",
     "36 in for standing prep work, 30 in for a table-height island with chairs. Stools pair at 24 to 26 in for the 36 in counter, and the 10 to 12 in gap between seat and top is what makes them comfortable."),
    ("How much overhang for island seating?",
     "12 in of knee space minimum, 15 in for a counter you eat at. Below 10 in nobody can sit square to the counter without their knees hitting the panel."),
    ("Is a rolling kitchen cart a substitute for an island?",
     "Only if the aisle can spare it: the cart needs its own 24 to 30 in footprint plus 36 in to pass. A cart works in a 10 ft kitchen; a fixed island usually does not."),
    ("How much clearance between island and fridge?",
     "36 in from the island edge to the fridge door, and 42 in if the fridge door opens toward that aisle. Fridges are the appliance that turns a working aisle into a squeeze."),
]

FAQ["kitchen-storage"] = [
    ("What depth should pantry shelves be?",
     "12 to 14 in holds cans two deep and cereal boxes without hiding what is behind them. 18 in shelves look generous and then become the place things get lost."),
    ("How deep should a base cabinet be?",
     "24 in of cabinet box plus the counter overhang, so 25 to 26 in against the wall. Aisle width is measured from the counter edge, which is where most plans go wrong."),
    ("How high should reachable storage stop?",
     "72 in. Above that you need a step stool, so the top shelf belongs to seasonal items and bulk buys, not to daily use."),
    ("How much room does a pull-out pantry need?",
     "A 12 to 15 in wide pull-out needs 30 to 36 in of clear floor in front to open fully. Narrow pull-outs that open into a 24 in walkway are the reason pantries feel cramped."),
    ("How much weight can a pantry shelf hold?",
     "About 40 to 50 lb per linear foot for a 0.75 in shelf on two brackets; less if it is a floating shelf. Cans and jars should never be stored above head height."),
    ("What storage works in a 24 in gap?",
     "A 12 in wide pull-out or a stack of 15 in baskets on runners. Anything deeper than the gap itself means the door never closes, so measure the clear opening, not the cabinet front."),
]

FAQ["comforters"] = [
    ("What size comforter for a queen bed?",
     "About 90 x 90 in, giving 6 to 8 in of overhang on each side and 10 to 12 in at the foot. A 88 x 92 in comforter on a 60 x 80 in mattress is the size that actually drapes."),
    ("Comforter or duvet insert?",
     "A comforter is one piece and easier to make; a duvet insert plus a cover gives you a washable top layer and a changeable look. Both need the same overhang numbers to look right."),
    ("How thick should a comforter be?",
     "2 to 4 in of loft for year-round use, 4 to 6 in for winter. Too thick and it will not tuck under the foot of the bed; too thin and it reads as a blanket."),
    ("What fill is warmest for the weight?",
     "Down or down-alternative gives the most loft per ounce; cotton and polyester battings are heavier for the same warmth. For a 10 to 12 lb comforter, down is warm at roughly half the weight."),
    ("How often should a comforter be washed?",
     "Every two to three months, or monthly if pets sleep on the bed. A front-loading machine on a gentle cycle with two rinse cycles is what keeps the loft from clumping."),
    ("Can a king comforter go on a queen bed?",
     "It will fit but drape to the floor on both sides, which reads as the wrong size. A king comforter belongs on a king or a queen with a deep mattress plus a thick topper."),
]

FAQ["sheets-pillowcases"] = [
    ("What pocket depth do I need for my mattress?",
     "Match the finished mattress height: standard sheets fit up to about 14 in, deep-pocket sets 15 to 18 in. A 12 in mattress with a 3 in topper needs deep pockets, not standard."),
    ("What size sheets for a full or queen bed?",
     "Full is 54 x 75 in and queen is 60 x 80 in. They are not interchangeable: a full sheet on a queen pops off the corners the first night."),
    ("What thread count is worth paying for?",
     "200 to 400 in cotton is the useful band. Above 400 the figure is usually multi-ply maths rather than finer yarn, and the hand feel stops improving."),
    ("Percale or sateen?",
     "Percale is a crisp plain weave that sleeps cool; sateen is a satin weave that drapes and sleeps warmer. Choice is about temperature, not quality."),
    ("How many pillowcases come in a set?",
     "Two, in standard queen or king. King pillowcases at 20 x 40 in are the ones that fit 20 x 36 in king pillows without a bare end."),
    ("How often should sheets be washed?",
     "Weekly, in the hottest water the fabric allows. Two sets in rotation is the practical minimum, because sheets take a full wash cycle plus drying time."),
]

FAQ["home-organisation"] = [
    ("Where do I start organising a home?",
     "The room you walk into first, with three bins: keep, relocate, leave. Physical decluttering before buying bins is the order that works; storage bought first usually becomes more clutter."),
    ("How deep should storage bins be?",
     "12 to 16 in for shelves, 18 in for floor stacking. Deeper than the shelf means the back half never gets used, and that is where things go missing."),
    ("How much clear floor should storage leave?",
     "36 in of walkway in a room people use daily, 24 in in a closet or utility area. Storage that blocks the walkway gets moved, and then it is clutter again."),
    ("Should storage be hidden or visible?",
     "Visible for things used weekly, closed for everything else. A rule of thumb: if it does not get touched in a month, it belongs behind a door."),
    ("How many bins per shelf?",
     "Two to three per 36 in of shelf, sized to the shelf depth rather than the wall. Full shelves stop being storage and start being a pile with a lid."),
    ("What height is easiest to use?",
     "Between 24 and 60 in from the floor is the daily band. Below 12 in only fits boxes, above 72 in needs a stool."),
]

FAQ["file-cabinets-storage-cabinets"] = [
    ("What depth should a file cabinet be?",
     "18 to 20 in for letter files, 24 to 26 in for legal. Deeper cabinets are not better cabinets; the drawer only travels what the file length needs."),
    ("How much room does a file drawer need to open?",
     "24 in of clear floor in front for the drawer plus standing room, so 30 in is the working aisle. A cabinet placed 18 in from a desk is the classic small-office mistake."),
    ("Vertical or lateral filing?",
     "Lateral (wide) cabinets hold more per drawer and double as a shelf; vertical ones fit narrow gaps. Lateral needs about 36 in of width, vertical 15 to 18 in."),
    ("How much weight does a file cabinet hold?",
     "A letter-size drawer is typically rated 60 to 100 lb. Overloading the top drawer is what makes cabinets tip, so keep the heavy binders low."),
    ("Should filing cabinets be locked?",
     "Yes for anything with personal data, and check the lock is on the top drawer only in some models. A cabinet that locks one drawer and leaves the rest open is a false sense of security."),
    ("How tall a cabinet before it needs anchoring?",
     "Above 48 in, fix it to the wall. A 60 in cabinet full of files is a tipping risk, especially with the top drawer open."),
]

FAQ["wall-mounted-mirrors"] = [
    ("How high should a wall mirror hang?",
     "Centre at 57 to 60 in from the floor for a general mirror; 60 to 66 in beside a bed. The centre, not the top edge, is what the eye reads."),
    ("What size mirror above a console table?",
     "Two-thirds the console width, with 6 to 8 in between the mirror bottom and the tabletop. Wider competes with the furniture; narrower looks like a bathroom mirror."),
    ("How much weight can drywall hold?",
     "A single drywall anchor holds 20 to 40 lb; a stud holds 80 to 100 lb. A 30 lb mirror on one plug is the most common wall failure in a home."),
    ("Round or rectangular for a hallway?",
     "Round at 24 to 30 in for a single-mirror hallway; rectangular full-length for a dressing corridor. Either way, keep the mirror clear of the door swing."),
    ("Can a mirror go above a sofa?",
     "Yes, 8 to 10 in above the back, centred on the sofa. Above a 84 in sofa a 40 to 48 in wide mirror reads as intentional; a 20 in one reads as a leftover."),
    ("How do I avoid distortion in a wall mirror?",
     "Choose 3 to 5 mm glass over thin 2 mm for large sizes, and avoid mirrors wider than 36 in with no backing. Thin glass bows and makes faces look long."),
]

FAQ["outdoor-patio-furniture"] = [
    ("How much space does a patio set need?",
     "A 32 to 36 in deep sofa wants 36 in of clear walkway in front; a dining set wants 36 in from the table edge so chairs can pull out and someone can pass behind."),
    ("What materials survive a wet climate?",
     "Powder-coated aluminium or steel frames, HDPE wicker and teak. Fabric matters as much: solution-dyed acrylic holds colour where polyester fades in two seasons."),
    ("How deep should patio sofa cushions be?",
     "22 to 24 in of seat depth, 5 to 6 in thick. Thinner cushions on a 36 in deep frame make a sofa you sit forward on."),
    ("Can patio furniture stay outside all winter?",
     "Frames yes in most climates, cushions no. Bring cushions in or into a dry box 24 in deep, and cover frames so leaves do not hold water in the joints."),
    ("How heavy a base for a patio umbrella?",
     "About 50 lb for a 9 ft free-standing canopy, more for cantilever. A plate that is too light is the usual reason an umbrella tips rather than shades."),
    ("What is the right table height for patio dining?",
     "28 to 30 in for dining chairs, 36 in for counter-height stools. Outdoor bars at 42 in need 28 to 30 in stools, the same 10 to 12 in gap as indoors."),
]

FAQ["dining-room"] = [
    ("How many seats fit a dining room?",
     "Table length plus 36 in on each side for pull-out and walk-behind. A 12 ft room takes a 72 in table and six seats; a 10 ft room realistically takes four to six tight."),
    ("How wide should the walkway behind chairs be?",
     "36 in to walk behind a seated diner, 30 in to sit and stand. The 36 in figure is what decides the room, not the table."),
    ("How high should a dining room pendant hang?",
     "30 to 36 in from the shade bottom to the tabletop. Lower blocks eye contact across the table; higher lights the ceiling."),
    ("What size rug under a dining table?",
     "Table plus 24 in on every side, so a 72 x 40 in table wants an 8 x 10 ft rug. Chairs should stay on the rug when pulled out."),
    ("Sideboard depth and walkway?",
     "18 in of depth, 36 in of walkway in front. The sideboard is the piece people stand at while serving, so its aisle is the one that gets used."),
    ("Where does the bar cart go?",
     "Against a wall or in the corner, 18 in clear of the table's chair pull-out. A cart in the serving path turns a dining room into a slalom."),
]

FAQ["bedroom-storage"] = [
    ("How deep should a bedroom wardrobe be?",
     "24 in inside for a hanging rail, 28 in if hinged doors open into the room. Sliding doors keep the room clear but need the same 24 in inside."),
    ("How much room does a dresser need?",
     "24 in of drawer travel plus standing space, so 30 to 36 in in front. A dresser 18 in from the bed is the most common small-bedroom mistake."),
    ("What fits under a bed?",
     "8 to 12 in of clearance takes rolling boxes; 6 in only takes flat bags. Below 4 in nothing fits and the frame starts to look heavy."),
    ("How wide a storage bench at the foot of a bed?",
     "Two-thirds the bed width, with 24 in of clearance to use it. Wider and it becomes the thing you climb over to get into bed."),
    ("How high should bedroom shelving go?",
     "Keep daily items between 24 and 60 in; above 72 in needs a stool. In a bedroom, high shelves usually end up holding boxes nobody opens."),
    ("Where do out-of-season clothes go?",
     "Under the bed in flat 24 in wide boxes, or on a top shelf at 72 to 78 in. Either way, label the box by season so it does not become permanent."),
]

FAQ["makeupvanities"] = [
    ("What height should a makeup vanity be?",
     "30 in to the top for a seated user on an 18 in stool; 32 to 34 in if it doubles as a dresser. The test is elbows resting on the top without hunching."),
    ("How much room does a vanity stool need?",
     "24 in of pull-out from the vanity front plus the stool's own 16 to 18 in depth. A vanity against a wall with 20 in of clearance is a stool you cannot use."),
    ("How wide a vanity for a small room?",
     "36 to 42 in single-seat; 48 in if the drawers need to open past the stool. Add 6 to 8 in either side for a mirror wider than the cabinet."),
    ("What lighting works at a vanity?",
     "Two sources at face height, 60 to 66 in, at either side — not one overhead. Overhead light alone puts shadows under the eyes."),
    ("How deep should vanity drawers be?",
     "12 to 14 in inside is enough for palettes and bottles standing up. Deeper drawers mostly collect things laid flat."),
    ("Vanity with a mirror: how high?",
     "Mirror bottom 6 to 8 in above the top, centre near eye level when seated — about 50 to 56 in from the floor. Fixed mirrors higher than that force you to look up."),
]

FAQ["floor-lamps"] = [
    ("How tall should a floor lamp be next to a sofa?",
     "58 to 64 in to the shade so it sits at or just above eye level when seated. Taller glares; shorter lights the floor."),
    ("How much floor space does a floor lamp need?",
     "A 10 to 12 in base plus 6 in from the wall. Tripod bases need 20 to 24 in across, which is the version that fits behind a sofa."),
    ("What shade size for a reading lamp?",
     "12 to 16 in across the bottom, with the bottom edge around 40 to 44 in from the floor when seated. That puts light on the page, not on the ceiling."),
    ("How bright should a floor lamp be?",
     "800 to 1,500 lumens for reading, 400 to 800 for ambient. One 1,500 lumen lamp in a corner is brighter than three 500 lumen ones in the same room."),
    ("Arc lamp or straight floor lamp?",
     "Arc when the light needs to reach over a sofa or table and there is no side table; straight when it stands beside a chair. Arc lamps need a heavy base — 30 to 40 lb for a 7 ft reach."),
    ("Where does a floor lamp go in a small room?",
     "Behind or beside the sofa, never in the walkway. A lamp with a 12 in base in a 36 in path is the thing everyone trips on."),
]

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { id handle title } } }"""
M = """mutation($values: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $values) { userErrors { field message } } }"""

for handle, items in FAQ.items():
    n = gql(Q, {"q": "handle:" + handle})["collections"]["nodes"]
    if not n:
        print("%-32s MISSING" % handle); continue
    payload = json.dumps([{"q": q, "a": a} for q, a in items], ensure_ascii=False)
    r = gql(M, {"values": [{"ownerId": n[0]["id"], "namespace": "custom", "key": "faq_json", "type": "json", "value": payload}]})["metafieldsSet"]
    print("%-32s %-30s n=%d userErrors=%s" % (handle, n[0]["title"][:30], len(items), r["userErrors"]))
