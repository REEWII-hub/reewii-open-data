# -*- utf-8 -*-
"""Append a method / limits / citation block to five high-traffic data pages (idempotent)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PAGES = {
    "sofa-sizes": (
        "Room depth comes from two formulas: <code>room_depth_in = back_clear_in + depth_in + front_walkway_in</code>, and with a coffee table <code>room_depth_coffee_in = back_clear_in + depth_in + coffee_gap_in + coffee_table_depth_in + walkway_past_table_in</code>. Depth and seat height are editorial medians of US retail three-seat sofas, rounded to the inch.",
        "It treats a sofa as a box. It does not model a chaise, a recliner in the open position, or a curved back, and it says nothing about whether the piece passes a door — that is the doorway dataset. Heights exclude legs added after delivery."),
    "rug-sizes": (
        "Each layout applies one clearance rule: 8 in of rug beyond the sofa on each side and 18 in in front of the seats; 24 in around a dining table for chair pull-out; 18 in on each side of a bed and 24 in at the foot; 3 in of bare floor at either side of a runner. The nearest standard size is the smallest rectangle that covers the requirement after allowing a 90° rotation.",
        "The rule is a floor, not a taste. It assumes the sofa front legs sit on the rug and does not account for a sectional's chaise, a rug under a bed with a bench, or irregular rooms where the rectangle cannot be centred."),
    "mattress-sizes": (
        "Frame footprint is the mattress plus a 2 in rail on each side and a 4 in headboard allowance at the head end. The wall-to-wall room column adds a 30 in walkway on the open side; a room that also holds a dresser needs the dresser's 24 in of drawer travel on top.",
        "Mattress thickness is not part of the footprint, so a 14 in hybrid and an 8 in innerspring occupy the same plan. Adjustable bases and platform beds with wings exceed the rail allowance, and canopy beds are outside the model entirely."),
    "dining-table-sizes": (
        "Seat count assumes 24 in of table edge per diner. Room size adds 36 in on each side for chair pull-out plus a walk-behind lane, which is why a six-seat 72 in table wants about 144 in of room length.",
        "It counts seats, not elbows: a table that seats six at 24 in each will feel tight with place settings and a centrepiece. Round tables are treated as circles with the same edge-per-diner rule, and extendable leaves are measured in their closed state."),
    "closet-aisle": (
        "Aisle width is measured between garments, not between closet walls, because a hanging rail takes 24 in of depth. The 42 in figure is the two-person version of the same measurement.",
        "It assumes a front-to-back hanging rail. Walk-in closets with two rows on the same wall, angled shoe ramps, or pull-out accessories change the usable depth and are not modelled here."),
}

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id handle title body } } }"""
U = """mutation($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) { page { handle } userErrors { field message } } }"""

for handle, (method, limits) in PAGES.items():
    n = gql(Q, {"q": "handle:" + handle})["pages"]["nodes"]
    if not n:
        print("%-24s MISSING" % handle); continue
    pg = n[0]
    body = pg["body"] or ""
    if "rw-dp-notes" in body:
        print("%-24s already has notes (%d chars)" % (handle, len(body))); continue
    block = """
<section class="rw-dp-notes" style="margin:32px 0 8px;">
  <h2>Method, limits and citation</h2>
  <h3>How the numbers are computed</h3>
  <p>%s</p>
  <h3>What this table does not model</h3>
  <p>%s</p>
  <h3>How to cite it</h3>
  <p>ReeWii Open Data, table <code>%s</code>, version 2.4.0 (concept DOI <a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a>). Quote the row id with the number so a reader can check it; the full set is 25 tables, 287 rows, CC BY 4.0.</p>
</section>
""" % (method, limits, handle)
    new = body.rstrip() + "\n" + block
    r = gql(U, {"id": pg["id"], "page": {"body": new}})["pageUpdate"]
    print("%-24s %d -> %d | userErrors %s" % (handle, len(body), len(new), r["userErrors"]))
