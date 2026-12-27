# -*- coding: utf-8 -*-
"""Create the doorway/stair/elevator fit-check article in All About Home Decoration."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

HANDLE = "will-it-fit-doorway-stair-elevator-checklist"
TITLE = "Will It Fit? The Doorway, Stair and Elevator Checklist to Run Before You Buy"
SUMMARY = ("Three measurements decide whether furniture reaches the room: the smallest face of the piece, "
           "the tightest clear opening on the route, and the circle a turn needs.")
TAGS = ["doorway clearance", "furniture delivery", "stair clearance", "moving furniture", "small apartment"]

BODY = """
<p class="rwa-lead">Most furniture returns are not about taste. They are about a piece that could not get to the room. The check takes ten minutes and three numbers, and it is worth doing before you pay rather than on delivery day.</p>

<h2>The three numbers that decide it</h2>
<p>A doorway does not check the volume of what goes through it. It checks one rectangle: the cross-section you present at the frame. So the first number is the <strong>smallest face</strong> of the piece — the two smallest of its three dimensions, because you can turn it upright, on its side, or end-first. The second is the <strong>tightest clear opening</strong> on the whole route, measured between the jamb faces with casing and door slab excluded. The third is the <strong>clear circle a turn needs</strong>, which is the diagonal of the two largest dimensions, because a rigid rectangle rotating 90° sweeps exactly that.</p>
<p>Crucially, the length of a sofa is usually not the problem. The depth is. A three-seat sofa runs about 36 in front to back, so it needs a 36 in clear opening, and a 32 in opening misses it by 4 in no matter how you turn it in the room.</p>

<h2>Step 1 — measure the piece, including the parts that come off</h2>
<ol>
<li>Take all three dimensions: length, depth front to back, and height to the highest point.</li>
<li>Note what is removable. Arms, legs, back cushions and a mattress topper come off in most moves, and they change the face at the frame.</li>
<li>For a sectional, measure each piece. A 90° corner module is usually the widest single piece, not the sofa as sold.</li>
<li>For a mattress, measure the roll: a queen rolled is about a 10 in coil, which is why it passes doors a frame does not.</li>
</ol>

<h2>Step 2 — measure the route, not the room</h2>
<p>The binding measurement is the tightest point on the path from the front door to the spot, in this order:</p>
<ul>
<li><strong>Entry door.</strong> Clear width and clear height. A nominal 32 in door usually measures about 31.5 in clear; a nominal 30 in door about 29 to 29.5 in.</li>
<li><strong>Hallway or corridor.</strong> Width at the narrowest point, plus any radiator, shoe cabinet or door that swings into it.</li>
<li><strong>Stair or elevator.</strong> Stair width, whether there is a winder or a 90° turn at the top, and how deep the landing is. In an elevator, the door clear width and the cab depth are separate numbers, and the cab depth is the one that traps long pieces.</li>
<li><strong>Room door and the turn inside it.</strong> The last door is often the narrowest, and the turn from the hall into the room is where the pivot circle matters.</li>
</ul>

<h2>Step 3 — run the three tests</h2>
<h3>Face at the frame</h3>
<p>Put the two smallest dimensions against the clear opening: the smaller one across, the larger one up. If that pair fits, the piece walks through front-on. This is the test that passes or fails 90% of moves.</p>
<h3>Tilt</h3>
<p>A rigid rectangle can be rotated inside the opening, and the saving is real but small — it only pays when the <strong>height</strong>, not the width, is the binding number. A tilt never lets a 36 in face through a 32 in opening, because the narrowest shadow the piece can cast is its smaller side.</p>
<h3>Pivot circle</h3>
<p>Rotating a piece 90° at a corner needs clear space as wide as its diagonal: about 91 in for an 84 × 36 in sofa. That has to come from a landing or an empty room, not from the width of the corridor. A straight run only has to beat the door the piece already came through.</p>
<p>Run the numbers for your own pieces with the <a href="/pages/doorway-fit-calculator">doorway fit calculator</a> — it returns pass or fail, the narrowest door that still clears the piece, what a tilt buys, and the pivot circle for your dimensions.</p>

<h2>Step 4 — the four moves that actually save a delivery</h2>
<table>
<thead><tr><th>Move</th><th>What it changes</th><th>Typical case</th></tr></thead>
<tbody>
<tr><td>Take the arms off</td><td>Drops the face at the frame by 6 to 10 in</td><td>A 36 in deep sofa through a 30 in door</td></tr>
<tr><td>Carry it on its side</td><td>Puts the depth across the opening instead of the height</td><td>A wardrobe that clears at its 24 in depth</td></tr>
<tr><td>Roll the mattress</td><td>Turns a 60 in width into a 10 in coil</td><td>Any apartment stairwell</td></tr>
<tr><td>Lift over the banister</td><td>Bypasses a turn that the piece cannot pivot through</td><td>Narrow stair with a winder at the top</td></tr>
</tbody>
</table>
<p>What does not help: twisting harder, removing the door slab but not the frame, or trusting that a piece “came in through a door like this” somewhere else. The opening is a number.</p>

<h2>Step 5 — delivery day</h2>
<ul>
<li>Move the mat, the console and the shoe rack before the crew arrives; they are the things that turn a passing door into a failing one.</li>
<li>Clear the stair landing and the room doorway, not just the front hall.</li>
<li>Tell the carrier about the elevator: cab depth, door width, and whether a service lift is required.</li>
<li>Keep the packaging for 30 days if the piece is returnable — it is the condition most return policies ask for.</li>
</ul>

<h2>What the numbers come from</h2>
<p>The clear widths here follow the ReeWii <a href="/pages/doorway-stair-clearance">doorway and stair clearance dataset</a>: 12 moves through 30, 32, 34 and 36 in openings, each row naming the dimension that fails. The dataset deliberately leaves out the tilt sweep and the pivot circle; the calculator models both. For the sofa-specific version of the same question, start with <a href="/pages/sofa-through-door">will a sofa fit through a 32 in door</a>, and size the piece itself with the <a href="/pages/sofa-size-calculator">sofa size calculator</a> before checking the route.</p>
<p class="rwa-note">Editorial clearances for furniture moves, not building-code requirements. Egress and accessibility rules are different: IRC R311.2 calls for a 32 in clear egress door, R311.6 a 36 in hallway and R311.7.1 a 36 in stair, and ADA sets a 32 in clear opening on a 36 in accessible route.</p>
"""

FAQ = [
    {"q": "How do I know if furniture will fit through my door?",
     "a": "Measure the two smallest dimensions of the piece and the clear opening between the jamb faces. If the smaller of the two fits across the opening and the other fits the clear height, it walks through front-on."},
    {"q": "What is the standard US interior door size?",
     "a": "80 in tall, with 30 in and 32 in widths being the common residential sizes. A nominal 32 in door measures about 31.5 in clear once the jamb is counted, and a nominal 30 in about 29.5 in."},
    {"q": "Can a sofa go up a narrow stair?",
     "a": "Yes if the stair is no tighter than the door the sofa came through and the run is straight. A 36 in stair clears anything a 36 in door clears. A winder or a 90-degree turn at the top needs landing depth, which is where most narrow-stair moves fail."},
    {"q": "How deep does an elevator cab need to be for a sofa?",
     "a": "The cab depth has to carry the piece's length or its diagonal, not its depth. A 84 in sofa needs either a cab at least 84 in deep or a diagonal-friendly route; otherwise it goes up the stairs or comes in as a modular piece."},
    {"q": "Does removing the door help furniture fit?",
     "a": "Removing the slab gains the door thickness, usually 1.5 to 2 in. The frame and casing stay, so the clear opening only grows by that amount — often the last 2 in a move needs, rarely more."},
    {"q": "Why do sofas fail a 32-inch door when the door looks wide enough?",
     "a": "Because the binding dimension is depth, not width. A three-seat sofa is about 36 in front to back, so the face at the frame is 36 in wide however it is turned in the room. Four inches short is a fail, not a tight squeeze."},
]

BLOGS = """query { blogs(first: 5) { nodes { id handle } } }"""
ART = """
mutation($article: ArticleCreateInput!) {
  articleCreate(article: $article) {
    article { id handle title isPublished publishedAt blog { handle } }
    userErrors { field message }
  }
}"""
META = """
mutation($values: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $values) { metafields { namespace key } userErrors { field message } }
}"""

blogs = gql(BLOGS)["blogs"]["nodes"]
blog = [b for b in blogs if b["handle"] == "all-about-home-decoration"][0]
print("blog:", blog["id"])

existing = gql("""query($q: String!) { articles(first: 1, query: $q) { nodes { id handle } } }""",
               {"q": "handle:%s" % HANDLE})["articles"]["nodes"]
if existing:
    aid = existing[0]["id"]
    print("article exists:", aid)
else:
    d = gql(ART, {"article": {"blogId": blog["id"], "title": TITLE, "handle": HANDLE, "body": BODY,
                              "summary": SUMMARY, "tags": TAGS, "isPublished": True, "author": {"name": "Reewii"}}})["articleCreate"]
    print("create userErrors:", d["userErrors"])
    if d["userErrors"]:
        raise SystemExit(1)
    aid = d["article"]["id"]
    print("created:", aid, d["article"]["publishedAt"])

vals = [
    {"ownerId": aid, "namespace": "global", "key": "title_tag", "type": "single_line_text_field", "value": TITLE},
    {"ownerId": aid, "namespace": "global", "key": "description_tag", "type": "single_line_text_field", "value": SUMMARY},
    {"ownerId": aid, "namespace": "custom", "key": "faq", "type": "json",
     "value": json.dumps([{"question": f["q"], "answer": f["a"]} for f in FAQ], ensure_ascii=False)},
    {"ownerId": aid, "namespace": "custom", "key": "faq_json", "type": "json", "value": json.dumps(FAQ, ensure_ascii=False)},
    {"ownerId": aid, "namespace": "custom", "key": "faq_in_body", "type": "boolean", "value": "false"},
]
print("meta userErrors:", gql(META, {"values": vals})["metafieldsSet"]["userErrors"])
print("URL: https://reewii.com/blogs/all-about-home-decoration/" + HANDLE)
