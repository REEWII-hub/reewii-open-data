# -*- utf-8 -*-
"""Rewrite category-specific FAQs for the 12 highest-value collections (replaces boilerplate answers)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

FAQ = {}

FAQ["sofas"] = [
    ("What sofa width actually fits a normal wall?",
     "A three-seat sofa runs about 78 to 84 in wide and a two-seat about 58 to 64 in. Leave 12 to 18 in of breathing room on each side, so the wall needs roughly the sofa width plus 30 in if you want it to look placed rather than wedged."),
    ("Will a 36 in deep sofa fit through a 32 in door?",
     "No. A nominal 32 in door measures about 31.5 in clear once the jamb and stop are counted, and the narrowest face a sofa can present is its depth. Taking the arms off drops that face by 6 to 10 in, which is what actually gets it through."),
    ("How much floor space should be left in front of a sofa?",
     "A 36 in walkway is the working minimum for a main path; 42 in feels comfortable when people pass each other. A coffee table sits 16 to 18 in from the seat edge, and the room has to hold table depth plus walkway behind it, not just the sofa."),
    ("What rug size goes under a three-seat sofa?",
     "A 6 x 9 ft rug. The sofa footprint plus 8 in on each side and 18 in in front works out to about 100 x 56 in, and 6 x 9 ft covers it with the least waste. An 8 x 10 is the roomier option for a 96 in wall."),
    ("What seat height and back height should I look for?",
     "Seat height 17 to 19 in puts most adults' feet flat on the floor with knees near 90 degrees. Back height 30 to 34 in supports the shoulders; anything lower is a lounge piece and reads smaller in a large room."),
    ("Can a sofa go up a narrow stair?",
     "Only if the stair is no tighter than the door it came through. A straight run behaves like the door width, but a 90 degree turn at the top needs a landing as deep as the sofa's diagonal, about 91 in for an 84 x 36 in piece."),
]

FAQ["beds"] = [
    ("What is the footprint of a queen versus a king?",
     "The mattress is 60 x 80 in for a queen and 76 x 80 in for a king. A frame adds about 2 in each side and a headboard 3 to 4 in at the head end, so plan on roughly 64 x 86 in and 80 x 86 in of floor."),
    ("Will a king bed fit in a 10 x 10 ft room?",
     "It fits physically but not comfortably. A 76 in king plus frame is about 80 in wide, and bedroom circulation wants 30 in on the open sides, so the room needs about 140 in across. A 120 in room leaves a squeeze on both sides."),
    ("How tall should nightstands be next to the bed?",
     "Within 2 in of the mattress top, typically 24 to 28 in for a standard bed on a 10 to 12 in frame. Taller reads as a second focal point; much lower and the lamp drops below eye level when you sit up."),
    ("How thick a mattress fits a standard sheet set?",
     "Most sheet sets take a 10 to 14 in mattress. Above 15 in you need deep-pocket sheets, and a hybrid or pillow-top usually lands at 12 to 14 in, so check the finished height rather than the coil count."),
    ("What clearance should be left under the bed?",
     "8 to 12 in clears most storage boxes without a dust trap; 6 in is the practical floor if you only want a vacuum to pass. Below 4 in nothing fits and the frame starts to look heavy."),
    ("What rug size goes under a queen bed?",
     "An 8 x 10 ft rug. Placed two-thirds under the bed it extends about 18 to 24 in on each side and past the foot, which is what makes the bed read as anchored rather than floating."),
]

FAQ["living-room"] = [
    ("How wide does the main walkway through a living room need to be?",
     "36 in is the working minimum for a path people use daily, and 42 in is comfortable when two people pass. Measure it at the tightest point, usually between the sofa and a console or the coffee table."),
    ("What size coffee table goes with my sofa?",
     "About two-thirds the sofa length, so a 48 in table under an 84 in sofa. Keep 16 to 18 in between the table and the seat edge; deeper gaps make people reach, tighter ones make knees hit."),
    ("How far should the TV sit from the sofa?",
     "Roughly 1.6 times the screen diagonal. A 65 in TV lands around 104 in from the seat, a 55 in around 88 in. Measure from the seat back, not the wall, because the sofa depth eats the distance."),
    ("What rug size for a living room with a sectional?",
     "An 8 x 10 ft rug is the floor for most sectionals and 9 x 12 for a 120 in wall. Front legs on the rug and 18 in of rug in front of the seats is the pattern that reads finished."),
    ("How much space does a sofa and two chairs need?",
     "A conversation circle of 8 to 10 ft across, measured seat front to seat front, keeps voices at normal volume. Below 7 ft the group feels like a queue; above 12 ft people raise their voices."),
    ("How high should art hang above a sofa?",
     "Centre the piece at 57 to 60 in from the floor, with 8 to 10 in between the frame bottom and the sofa back. That keeps it connected to the furniture instead of floating toward the ceiling."),
]

FAQ["bedroom"] = [
    ("How much space is needed around a bed?",
     "30 in is the minimum aisle; 36 in is what lets two people dress at once. Measure from the bed edge to the wall or dresser front, and remember the dresser needs its own drawer travel."),
    ("How much room does a dresser need in front of it?",
     "24 in of clear floor for the drawers to open plus the person standing there. A 36 in aisle in front of a closed dresser is the comfortable version, which is why dressers and beds compete for the same wall."),
    ("What depth does a wardrobe need?",
     "24 in of internal depth for hanging clothes on a standard rail, 28 in if the doors are hinged and open toward you. Sliding doors save the swing but add track depth, so the unit still lands near 24 in."),
    ("How long a wall does a queen bed and two nightstands need?",
     "About 100 in: 60 in of mattress, roughly 2 in of frame each side, and a 20 in nightstand on each end. Add a headboard's 3 to 4 in if it is wider than the mattress."),
    ("How high should a ceiling fan hang?",
     "Blades at least 7 ft above the floor and 30 in from the nearest wall for airflow. In a room with a low bed frame, mount so the downrod keeps blades above head height when someone stands on the mattress."),
    ("What rug size for a bedroom?",
     "8 x 10 ft for a queen or king, placed so it extends 18 to 24 in past each side of the bed. A 5 x 8 works only as a foot-of-bed runner, which reads smaller than the room usually wants."),
]

FAQ["furniture"] = [
    ("What should I measure before ordering furniture?",
     "Three things: the two smallest dimensions of the piece, the clear opening of the tightest door on the route, and the floor space the piece needs to work, not just to sit. Doorway and stair clearance is where most returns begin."),
    ("How do I know a piece will fit through my door?",
     "Compare the smaller of the piece's two smallest dimensions against the clear opening. A nominal 32 in door is about 31.5 in clear; if the piece's narrowest face is bigger than that, it does not go through at any angle."),
    ("Do I need to measure the stair as well as the door?",
     "Yes. A straight stair behaves like a door width, but a winder or a 90 degree turn at the top needs landing depth equal to the piece's diagonal, which is where narrow-stair deliveries fail."),
    ("How long do I have to return a piece that does not fit?",
     "ReeWii accepts returns within 30 days on unused items in their original packaging, which is why the carton is worth keeping until the piece is in place and inspected."),
    ("Which rooms does ReeWii cover?",
     "Living room, bedroom, dining and kitchen, home office, outdoor, plus lighting, storage and decor. Sizing pages exist for sofas, beds, tables, rugs, wardrobes and doorways, so the numbers can be checked before checkout."),
    ("Is assembly required?",
     "Most large pieces ship flat or partly assembled and need legs, handles or hardware fitted; small decor arrives ready to place. Check the product page for the assembly note on the specific item rather than assuming either way."),
]

FAQ["outdoor"] = [
    ("Which outdoor materials last longest?",
     "Powder-coated steel frames, all-weather wicker over aluminium, teak and HDPE plastics handle sun and rain best. Fabric matters as much as frame: solution-dyed acrylic holds colour where polyester fades within two seasons."),
    ("How much space does a patio sofa set need?",
     "A 32 to 36 in deep sofa needs 36 in of clear walkway in front and 24 in behind the chairs. Dining sets want 36 in from the table edge so a chair can pull out and someone can pass behind it."),
    ("How do I size a patio furniture cover?",
     "Measure width, depth and height of the piece at its widest point and add 2 in to each dimension. A cover that fits tight traps condensation, and one that is 6 in loose flaps and tears at the corners."),
    ("Where do I store cushions over winter?",
     "Any dry box at least 24 in deep keeps a four-seat cushion set flat without folding creases. Store them dry, not damp, or the foam keeps the smell of the season all year."),
    ("How heavy a base does a 9 ft umbrella need?",
     "Around 50 lb for a cantilever or free-standing 9 ft canopy, more if the site is windy. A plate that is too light is the usual reason an umbrella tips rather than shades."),
    ("Will outdoor furniture fade in direct sun?",
     "All-weather wicker and solution-dyed fabric hold colour for years; untreated wood greys and powder coats chalk at the edges. Fading is a material question, so read the finish before the shape."),
]

FAQ["dining-kitchen"] = [
    ("How much table edge does each diner need?",
     "24 in of edge per person, so a 60 in round table seats six and a 72 in rectangular table seats six comfortably or eight tight. Below 24 in elbows meet and plates overlap."),
    ("How much space behind dining chairs?",
     "30 in lets someone sit down and stand up; 36 in lets another person walk behind a seated diner. That 36 in is what turns a dining room from usable to comfortable."),
    ("How high should pendants hang over a table?",
     "30 to 36 in from the shade bottom to the tabletop. Lower and it blocks eye contact across the table, higher and it lights the room instead of the plates."),
    ("What depth should a sideboard be?",
     "18 in of depth carries plates and serving pieces without becoming a counter. Then add 36 in of walkway in front, because the sideboard is the piece people stand at while serving."),
    ("What is the right bar stool height?",
     "The gap between seat and counter decides it: 10 to 12 in. A 36 in counter takes a 24 to 26 in stool, a 42 in bar takes 28 to 30 in, and the number on the box rarely matches the counter you own."),
    ("How wide should a kitchen island aisle be?",
     "42 in between island and the run behind it, and 48 in where stools sit, because a seated person takes about 36 in of depth. Narrower and the island becomes a traffic jam rather than a workspace."),
]

FAQ["home-office"] = [
    ("What desk depth do I need?",
     "24 in is the working minimum for a laptop and a notebook; 30 in lets a monitor sit at a proper distance with the keyboard in front of it. Depth, not width, decides whether the desk feels cramped."),
    ("How much space does a desk chair need behind it?",
     "30 in to roll back and stand up, 36 in if you also walk behind the desk. Measure from the desk edge with the chair pushed in, not with the chair already pulled out."),
    ("At what height should a desk sit?",
     "28 to 30 in for most people, set so forearms are level with the keyboard and elbows near 90 degrees. If the desk is fixed, adjust the chair and a footrest rather than the desk."),
    ("How far should a monitor be from my eyes?",
     "20 to 30 in, with the top of the screen at or just below eye level. A 27 in monitor at 24 in is the common sweet spot; a 32 in wants closer to 30 in."),
    ("How much room does a filing cabinet need?",
     "24 in in front for the drawer to open plus standing room, and 18 in of cabinet depth behind it. A vertical file is the piece that quietly eats a home office aisle."),
    ("What bookshelf depth fits normal books?",
     "12 in for standard hardbacks and paperbacks, 16 in for art folios and binders. Deeper shelves waste wall space and invite clutter to sit in front of the spines."),
]

FAQ["chairs"] = [
    ("What seat height should a dining chair have?",
     "17 to 19 in from floor to seat, which pairs with a 28 to 30 in table. Accent chairs sit slightly lower at 16 to 18 in because they are read with a sofa, not a table."),
    ("How wide is a typical armchair?",
     "30 to 36 in wide and 32 to 36 in deep. Two armchairs facing a sofa want an 8 to 10 ft circle between seat fronts to keep conversation comfortable."),
    ("Counter stool or bar stool?",
     "A 36 in counter takes a 24 to 26 in stool; a 42 in bar takes 28 to 30 in. Either way the seat should finish 10 to 12 in below the surface it serves."),
    ("How much space should a chair leave to pull out?",
     "30 in for sitting and standing, 36 in to walk behind. In a tight dining room the chair pull-out is what decides the table size, not the tabletop itself."),
    ("What chair width fits a small room?",
     "Under 30 in wide keeps two chairs viable in a 10 ft room; above 34 in one chair plus a side table is the realistic arrangement. Depth matters too: 36 in deep chairs eat the walkway."),
    ("Should accent chairs match the sofa?",
     "Match the seat height and the leg finish, not the fabric. A pair of 17 in accent chairs around a 17 in sofa seat reads as a set even in a different colour, while mismatched seat heights read as a mistake."),
]

FAQ["tables"] = [
    ("What coffee table size goes with an 84 in sofa?",
     "About 48 to 56 in long, at two-thirds the sofa length, with 16 to 18 in between the table and the seat edge. A 36 in table under a 84 in sofa looks like a side table that got lost."),
    ("How many people fit at a round dining table?",
     "A 48 in round seats four, a 60 in round seats six, at 24 in of edge each. Push to eight and the table needs 72 in, which usually means a rectangular top instead."),
    ("How tall should an end table be?",
     "Level with the sofa arm, usually 24 to 26 in. A table 2 in below the arm looks intentional; 6 in below looks like the wrong piece."),
    ("What depth should a console behind a sofa be?",
     "12 to 14 in, leaving 30 to 36 in of walkway behind it. A console deeper than 16 in turns the back of the sofa into a corridor."),
    ("How much room does a dining table plus chairs need?",
     "Table length plus 36 in on each side for chair pull-out and walk-behind, so a 72 in table wants about 144 in of room length. That figure is why a 6-seat table rarely works in a 10 ft room."),
    ("Round or rectangular for a small room?",
     "Round, under 48 in, when the room is square and people need to move around it. Rectangular works when one side is against a wall, because it uses the straight run instead of asking for corners."),
]

FAQ["decor"] = [
    ("How high should wall art hang?",
     "Centre at 57 to 60 in from the floor, which is gallery height. Over furniture, keep 8 to 10 in between the frame and the piece below so the two read as one arrangement."),
    ("How big should art be above a sofa?",
     "Two-thirds to three-quarters of the sofa width, so 56 to 63 in total for an 84 in sofa. That can be one wide piece or a pair, as long as the combined width lands in that band."),
    ("How high should a mirror sit above a dresser?",
     "6 to 8 in above the dresser top, with the mirror about two-thirds the dresser width. Lower and it hides the surface; wider and it competes with the wall."),
    ("How wide should a curtain rod be?",
     "4 to 6 in beyond the window frame on each side, mounted 2 to 4 in above it. Panels at 1.5 to 2 times the window width is what makes the window look larger than it is."),
    ("What size rug layers in front of a sofa?",
     "A 2 x 3 ft scatter rug in front of a chair or at the side of a sofa is enough to warm a cold floor. Anything larger starts competing with the main rug instead of accenting it."),
    ("How do I style a shelf without clutter?",
     "About a third of the shelf filled, objects in odd numbers and three heights. Books flat-stacked, one tall object, one small — the gaps are what make it read as styling rather than storage."),
]

FAQ["storage"] = [
    ("What depth does a wardrobe need for hanging?",
     "24 in of internal depth for clothes on a front-to-back rail, 28 in if hinged doors open outward. Less than 22 in and shoulders press against the doors."),
    ("How wide should a closet aisle be?",
     "36 in minimum between garments and the opposite wall, 42 in where two people use the closet. Measure between the hanging clothes, not between the closet walls, because garments take 24 in."),
    ("What shelf depth works for books and bins?",
     "12 in for books, 16 in for binders and art folios, 18 in for storage bins. A single 18 in shelf does all three, but 12 in shelves fit more rows in the same wall."),
    ("How much room does a dresser drawer need?",
     "24 in in front of the drawer face plus the standing space, so 30 in is the working aisle. A dresser placed 18 in from a bed is the most common storage mistake in a small bedroom."),
    ("What depth should garage or utility shelving be?",
     "18 in holds boxes and cans without hiding what is behind them; 24 in takes bulkier bins but needs a 30 in aisle in front. Depth plus aisle is the number that has to fit the room."),
    ("What depth is a storage bench?",
     "18 in of seat depth for sitting, 24 in if baskets go inside. A 15 in bench looks like a shelf with a cushion and is uncomfortable after ten minutes."),
]

FAQ["lighting"] = [
    ("How high should a pendant hang over a table?",
     "30 to 36 in from the shade bottom to the tabletop, and about 12 to 20 in narrower than the table so nobody's head meets it when standing."),
    ("What height for a floor lamp next to a sofa?",
     "The shade should sit at or just above eye level when seated, roughly 58 to 64 in from the floor. Lower and it lights the floor; much higher and it glares."),
    ("How high should wall sconces go?",
     "Around 60 to 66 in to the centre, or 66 to 72 in beside a bed. In a hallway, 60 in keeps them at shoulder height where they read as light rather than decoration."),
    ("How far apart should recessed lights be?",
     "About half the ceiling height between fixtures, so 4 ft apart on an 8 ft ceiling, and 2 to 3 ft from the wall. Closer spacing gives even light; wider gives pools."),
    ("What size chandelier for a dining room?",
     "Add the room's length and width in feet and treat that number as the diameter in inches — a 12 x 14 ft room takes about a 26 in chandelier."),
    ("How bright should a living room be?",
     "Roughly 20 lumens per square foot for general light, with task areas at 40 to 60. A 200 sq ft room therefore wants about 4,000 lumens spread across two or three sources, not one bright fixture."),
]

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { id handle title metafield(namespace: "custom", key: "faq_json") { id value } } } }"""
M = """mutation($values: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $values) { metafields { key } userErrors { field message } } }"""

for handle, items in FAQ.items():
    n = gql(Q, {"q": "handle:" + handle})["collections"]["nodes"][0]
    payload = json.dumps([{"q": q, "a": a} for q, a in items], ensure_ascii=False)
    r = gql(M, {"values": [{"ownerId": n["id"], "namespace": "custom", "key": "faq_json", "type": "json", "value": payload}]})["metafieldsSet"]
    print("%-14s %-18s n=%d userErrors=%s" % (handle, n["title"][:18], len(items), r["userErrors"]))
