# -*- utf-8 -*-
"""Batch 2: category-specific FAQs for another 12 collections."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

FAQ = {}

FAQ["office"] = [
    ("What should a home office actually contain?",
     "A desk 24 to 30 in deep, a chair with 30 in of roll-back, storage for paper, and a light source at desk height. The desk and the chair are the two pieces whose dimensions decide whether you can work in the room for an hour or a day."),
    ("How big must the room be for a home office?",
     "About 6 x 8 ft for one person: 60 in of desk plus 36 in of chair space, and 36 in behind the desk as a walkway. Below that the chair backs into the door or the desk backs into the bed."),
    ("Desk by a window or against a wall?",
     "Against a wall keeps the screen away from glare and gives the walkway to the room. A window desk works if you sit side-on to it rather than facing the glass, which is what makes screens readable at midday."),
    ("How much space for a printer and paper storage?",
     "A printer needs about 18 x 18 in of surface plus clearance to open the tray, and paper reams need 12 in of shelf depth. Both usually fit better on a separate low cabinet than on the desk."),
    ("Where should the desk light come from?",
     "Over the non-dominant shoulder, so a right-handed worker wants light from the left. A 24 to 28 in wide task lamp mounted at 15 to 18 in above the desk is the height that keeps the keyboard shadow off the work."),
    ("How do I keep a small office from feeling cramped?",
     "Keep one wall free, use a 24 in desk instead of 30 in, and put storage vertically rather than beside the desk. Clear floor is what reads as space; furniture count is what reads as clutter."),
]

FAQ["kitchen"] = [
    ("How much aisle width does a kitchen need?",
     "42 in between counter faces for one worker, 48 in where two people pass or a dishwasher opens. An island with seating needs 48 in, because a seated person takes about 36 in of depth."),
    ("What depth should base cabinets be?",
     "24 in of cabinet plus the counter overhang, so 25 to 26 in total against the wall. Aisle width is then measured from the counter edge, not the cabinet face, which is where plans usually go wrong."),
    ("How high should upper cabinets hang?",
     "18 in above the counter for a standard wall cabinet, 24 in above a range hood's cooking surface. Lower and the counter becomes unusable; higher and the top shelf stops being reachable."),
    ("What stool height for a kitchen island?",
     "10 to 12 in between seat and counter. A 36 in island takes a 24 to 26 in stool; a 42 in bar height takes 28 to 30 in. Stools that are 2 in wrong are the most common reason an island feels awkward."),
    ("How wide should a walkway past a dishwasher be?",
     "48 in from the counter edge opposite, because an open door is about 24 in and a person needs to stand in front of it. 42 in works if the dishwasher is at the end of the run."),
    ("How deep should pantry shelving be?",
     "12 to 14 in holds cans two deep and cereal boxes without hiding what is behind. 18 in shelves look generous and then become a place to lose things."),
]

FAQ["bedroom-furniture"] = [
    ("What are the core pieces for a bedroom?",
     "Bed, two nightstands, a dresser and a wardrobe if the closet is small. The bed and the dresser compete for the same wall, so measure drawer travel (24 in) before you place either."),
    ("How much room between the bed and the dresser?",
     "36 in, because the dresser needs 24 in of drawer travel plus standing space. 30 in is the tight version that works only if the drawers stop before the bed."),
    ("What size nightstand fits a queen bed?",
     "18 to 24 in wide, 16 to 18 in deep, and 24 to 28 in tall so it sits within 2 in of the mattress top. Deeper than 18 in and it blocks the drawer of a bedside chest."),
    ("How deep should a bedroom wardrobe be?",
     "24 in internally for a hanging rail, 28 in if hinged doors open into the room. Sliding doors keep the room clear but need the same 24 in inside."),
    ("How big a rug for a bedroom set?",
     "8 x 10 ft under a queen or king, extending 18 to 24 in past each side of the bed. A 5 x 8 leaves the nightstands off the rug, which makes the arrangement look unfinished."),
    ("What ceiling height does a tall headboard need?",
     "A 60 in headboard wants an 8 ft ceiling with at least 12 in above it. In a room with a ceiling fan, keep 30 in between the fan blades and the headboard so the fan does not read as part of the bed."),
]

FAQ["mirrors"] = [
    ("How high should a mirror hang above a dresser?",
     "6 to 8 in above the dresser top, with the mirror's centre near eye level when standing. Lower and it hides the surface you use every day."),
    ("How wide should a mirror be over a dresser?",
     "About two-thirds of the dresser width, so a 60 in dresser takes a 36 to 40 in mirror. Wider competes with the wall; narrower looks like a bathroom mirror that wandered in."),
    ("What size mirror for an entryway?",
     "Tall enough to show a standing person: 30 to 36 in wide and 60 to 72 in tall, hung with the centre at about 60 in. That is the size that makes a last-check possible."),
    ("Full-length mirror or wall mirror in a bedroom?",
     "Full-length if the closet is in another room, wall mirror above the dresser if the closet is beside it. Full-length wants 16 to 20 in of width and 60 in of height to show shoes."),
    ("Can a mirror make a small room feel larger?",
     "Yes, placed opposite a window or at the end of a corridor, where it reflects distance rather than a blank wall. A mirror facing a wall 3 ft away just doubles the wall."),
    ("How do I hang a heavy mirror safely?",
     "Into studs or with two anchors rated for twice the mirror's weight, and keep the bottom edge above 36 in if children use the room. Mirror glass is the heaviest thing on most walls."),
]

FAQ["tv-entertainment-furniture"] = [
    ("How wide a TV stand for my screen?",
     "The stand should be at least as wide as the TV and ideally 6 to 12 in wider, so a 65 in screen wants a 60 to 70 in stand. Narrower and the screen overhangs, which reads as unstable."),
    ("How high should a TV stand be?",
     "Top surface 24 to 30 in from the floor for a seated viewer, putting screen centre at eye level. Higher stands are for bedrooms, where the viewer is reclined."),
    ("How much space behind a TV stand?",
     "4 to 6 in for cables and ventilation, plus the walkway if people pass behind. A stand pushed flush to the wall is the usual reason cables get pinched."),
    ("What depth should a media console have?",
     "15 to 18 in carries a receiver and a console without hanging over the front. 20 in is only needed for large floor-standing speakers or a turntable."),
    ("How far should the sofa be from the TV?",
     "About 1.6 times the screen diagonal: 88 in for a 55 in screen, 104 in for a 65 in. Measure from the seat back, because sofa depth takes 36 in of that."),
    ("Do TV stands need to carry weight?",
     "Yes — check the shelf rating against the screen plus any receiver, and put the heaviest item on the bottom shelf. A 65 in screen is typically 40 to 55 lb before the stand."),
]

FAQ["desks-worksurfaces"] = [
    ("What desk size fits a laptop and a monitor?",
     "48 x 24 in is the minimum for a laptop plus an external monitor; 60 x 30 in is the size that lets both sit at a proper distance. Width decides how many things, depth decides how comfortable."),
    ("How high should a desk be?",
     "28 to 30 in for a fixed desk, set so the keyboard sits at elbow height. If your elbows are above the desk, the chair is too low, not the desk too short."),
    ("How much legroom under a desk?",
     "24 in of width and 26 in of height clear of drawers is what keeps knees free. A drawer pedestal on the wrong side turns a 60 in desk into a 36 in desk."),
    ("Standing desk: what height range?",
     "38 to 48 in covers most standing heights, with memory presets worth having. The test is elbows at 90 degrees with the keyboard on the surface, not a fixed number."),
    ("How much space does a desk chair need?",
     "30 in behind the desk to roll back, 36 in if someone walks behind. That clearance is measured with the chair pushed in, which is how it is actually used."),
    ("What desk for a small room?",
     "A 40 to 48 in desk at 24 in depth against a wall, with storage moved vertical. Anything deeper than 30 in eats the walkway that makes the room usable."),
]

FAQ["office-chairs"] = [
    ("What seat height should an office chair have?",
     "16 to 21 in adjustable, so the feet stay flat and the thighs are level. Fixed chairs at 18 in suit most desks at 29 in, but adjustability is what makes an 8-hour day possible."),
    ("How much space behind an office chair?",
     "30 in to roll back and stand, 36 in if the room is shared. Measure from the desk edge, and remember a reclined chair needs more room than an upright one."),
    ("What weight rating matters on an office chair?",
     "Look for 250 lb as the working baseline and 300 lb for larger builds, plus a gas lift rated to match. The cylinder, not the frame, is what fails first."),
    ("Armrests: fixed or adjustable?",
     "Adjustable, set so the elbows rest at 90 degrees and the shoulders stay down. Fixed armrests that are 2 in too high are the most common cause of shoulder ache at a desk."),
    ("How wide a chair for a small office?",
     "Under 26 in wide keeps the chair inside a 48 in desk footprint. Above 28 in the chair becomes the thing you walk around rather than past."),
    ("Do office chairs need a mat?",
     "On carpet, yes: a 48 x 36 in mat keeps casters from shredding the pile. On hard floor, casters marked for hard surfaces are enough and a mat just becomes a trip edge."),
]

FAQ["cabinets"] = [
    ("How deep should a storage cabinet be?",
     "12 to 16 in for paper, files and small bins; 18 to 24 in for larger items. Depth plus door swing is the number that has to fit the room, not depth alone."),
    ("How much space does a cabinet door need?",
     "The door's width plus a few inches of standing room, so a 24 in door wants 30 in of clear floor in front. Sliding doors remove that requirement entirely."),
    ("What cabinet height is usable?",
     "Shelves above 72 in stop being reachable without a stool, so plan the top shelf for seasonal storage. Below 12 in from the floor, only boxes fit."),
    ("How much can a shelf hold?",
     "About 20 to 30 lb per linear foot for a typical 0.75 in shelf on two supports; more with a centre support. Overloading is what makes shelves bow rather than break."),
    ("Wall cabinet or floor cabinet?",
     "Floor cabinets for weight and frequent use, wall cabinets to free floor space in a small room. A wall cabinet needs studs or anchors rated for the loaded weight, roughly 100 lb for a full one."),
    ("How do I keep cabinet storage usable?",
     "Keep 12 in of depth for most items, put the daily things between 24 and 60 in from the floor, and leave 20% empty. Full cabinets stop being storage and become a wall."),
]

FAQ["display-shelving-etageres"] = [
    ("What depth should a display shelf be?",
     "10 to 12 in for books and small objects, 14 in for larger ceramics. Deeper shelves invite two rows, and the back row disappears."),
    ("How tall can a freestanding shelf be before it needs anchoring?",
     "Above 48 in it should be fixed to the wall, and above 60 in anchoring is not optional. A 72 in etagere full of books is a tipping risk, not just a furniture choice."),
    ("How much weight per shelf?",
     "20 to 25 lb per linear foot for a thin etagere shelf, 40 to 50 lb for a solid unit with a centre support. Distribute heavy books low."),
    ("How many shelves for a gallery wall?",
     "Two or three at 12 to 16 in spacing, aligned to the art rather than the ceiling. More shelves read as storage; fewer read as display."),
    ("Shelf against a wall or freestanding?",
     "Against a wall when the room is narrow, freestanding when it can be walked around. A freestanding shelf needs 24 in of clearance to be useful from both sides."),
    ("How do I style shelves without clutter?",
     "A third filled, objects in odd numbers, and gaps left deliberately. Books flat-stacked with one object on top is the pattern that reads curated."),
]

FAQ["storage-benches"] = [
    ("What seat depth should a storage bench have?",
     "18 in for sitting, 24 in if baskets go inside. A 15 in bench is a shelf with a cushion and stops being comfortable after ten minutes."),
    ("How tall should an entryway bench be?",
     "17 to 19 in seat height, matching a dining chair, so shoes go on without stooping. Above 20 in it reads as a console and people stop sitting on it."),
    ("How much room does a bench need in an entry?",
     "The bench depth plus 36 in of clear floor for the door to open and a person to stand. Entry benches are usually the piece that blocks a front door."),
    ("What weight can a storage bench hold?",
     "A bench with a lift-up lid typically takes 200 to 300 lb of seated weight and 20 to 30 lb of contents. Check the hinge rating if it is used daily."),
    ("Bench with shoe storage: what depth?",
     "14 to 16 in of internal depth holds a men's size 12 shoe pair front-to-back. Shallower bins only take children's shoes or flip-flops."),
    ("Where does a storage bench work best?",
     "Foot of a bed, entry, or under a window in a hallway. In a bedroom it wants 24 in of clearance to open the lid without hitting the bed."),
]

FAQ["coat-racks"] = [
    ("How tall should a coat rack be?",
     "68 to 72 in puts the top pegs at reachable height for adults. Taller racks look elegant and then the top row stays empty."),
    ("How much space does a coat rack need?",
     "About 24 in of diameter including coats, plus 36 in of clear floor in front where people stand. A rack in a 24 in hallway becomes a door blocker."),
    ("How many coats fits a standing rack?",
     "6 to 8 on a three-tier rack, fewer in winter when coats are bulky. Weight rating matters: 30 to 40 lb is typical for a slim rack."),
    ("Freestanding or wall-mounted coat rack?",
     "Wall-mounted when floor space is tight and the wall has studs; freestanding when the entry is wide and you want it movable. Wall racks need anchors for loaded coats."),
    ("What height for hooks in a hallway?",
     "Adults at 60 to 66 in, children's hooks at 36 to 42 in. Mixed heights are what make an entry work for a family."),
    ("How deep should a coat rack pegs be?",
     "Pegs 4 to 6 in long keep a coat off the wall and let it dry. Shorter pegs bunch the shoulders and the coat slides off."),
]

FAQ["indoor-fireplaces-accessories"] = [
    ("How much clearance does a fireplace need?",
     "36 in of clear floor in front for safety and for sitting, and 12 in either side for accessories. Mantels and hearths are the two places clearance gets ignored."),
    ("What mantel height works?",
     "A mantel 48 to 54 in above the floor keeps art above the heat and reachable for decoration. Stockings and garlands want that height too."),
    ("How wide should a fireplace screen be?",
     "The opening plus 2 to 4 in each side, so a 36 in opening takes a 40 to 44 in screen. A screen narrower than the opening leaves a gap for sparks."),
    ("How far should furniture sit from a fireplace?",
     "36 to 48 in from the opening to the nearest seat, so feet stay warm without faces getting hot. Closer than 30 in and the front row is uncomfortable."),
    ("What log storage fits beside a fireplace?",
     "A 16 to 18 in wide rack or basket holds a evening's worth of logs. Bulk storage belongs outside the room, because indoor wood brings insects."),
    ("Can a fireplace be used as a focal point in a small room?",
     "Yes, if the furniture forms a 8 to 10 ft conversation circle in front of it. A fireplace with chairs pushed against the opposite wall just reads as a wall with a hole."),
]

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { id handle title } } }"""
M = """mutation($values: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $values) { metafields { key } userErrors { field message } } }"""

for handle, items in FAQ.items():
    n = gql(Q, {"q": "handle:" + handle})["collections"]["nodes"]
    if not n:
        print("%-30s MISSING" % handle); continue
    c = n[0]
    payload = json.dumps([{"q": q, "a": a} for q, a in items], ensure_ascii=False)
    r = gql(M, {"values": [{"ownerId": c["id"], "namespace": "custom", "key": "faq_json", "type": "json", "value": payload}]})["metafieldsSet"]
    print("%-30s %-22s n=%d userErrors=%s" % (handle, c["title"][:22], len(items), r["userErrors"]))
