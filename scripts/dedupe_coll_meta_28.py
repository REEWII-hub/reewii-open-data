# -*- utf-8 -*-
"""Differentiate 28 collections that currently share a meta description with another page."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

NEW = {
 "platform-beds-queen": "Platform beds in queen: a 60 by 80 in mattress plus 2 in of rail a side and 36 in at the foot, so plan 124 by 119 in of bedroom.",
 "platform-beds-king": "Platform beds in king: a 76 by 80 in mattress needs 140 by 119 in of room; a California king swaps to 72 by 84 and 136 by 123 in.",
 "bedroom-furniture-sets": "Bedroom sets are planned around the bed: a queen set wants 36 in on each side and 36 in at the foot, or 132 by 116 in of usable floor.",
 "bedroom-furniture-sets-full": "Full bedroom sets run 126 by 111 in of furniture footprint, with 36 in of aisle on the open sides and 24 in as the tight minimum.",
 "artificial-plants-and-trees-greenery": "Faux trees and greenery are bought to the corner they fill: canopy height matched to the art beside it, and a pot heavy enough not to tip.",
 "wind-chimes-and-bells-chime": "Wind chimes are tuned to the space they hang in: a low note for a porch, a high one lost beside traffic, because tube length sets the pitch.",
 "wine-racks-and-cabinets": "Wine racks and bar cabinets: a 60 in long, 20 in deep cabinet keeps 36 in clear in front, so it wants 92 in of wall run.",
 "storage-cabinets-and-lockers-wall": "Wall lockers are bought to the aisle in front: 24 in of shelf depth plus 36 in to stand makes 60 in of floor, 42 in where two banks face.",
 "dining-tables-rectangular": "Rectangular dining tables: 72 by 36 in seats six at 24 in per place, and the room needs 144 by 108 in once 36 in of aisle is added.",
 "coffee-tables-mdf": "MDF coffee tables: in front of an 84 in three-seater the top runs 42 to 56 in long and 24 in deep at 16 in high, 18 in off the sofa.",
 "industrial-and-area-lights-bay": "Industrial bay lights are bought to the ceiling they work under: a beam that spreads between trusses, and a driver rated for dust at that height.",
 "industrial-and-area-lights-street": "Street and area lights: a pole height and beam spread that put light on the path, not the neighbour, with mounting rated for the ceiling you have.",
 "security-and-flood-lights-flood": "Flood lights are bought by the cone they throw: a beam aimed at the path rather than the neighbour, and a housing that sheds water off the lens.",
 "security-and-flood-lights-exit": "Exit and egress lights: a drop that clears the tallest head at the table, and a battery that holds long enough to walk out of the room.",
 "sectional-sofas": "Sectionals: an L runs about 120 in along the long side and 90 in on the return, so plan 132 in across the room plus a 36 in walkway.",
 "sofas-and-loveseats-wood": "Wood-frame sofas and loveseats are judged by the seat height, whether the frame rocks, and the finish along the arm you touch every day.",
 "furniture-sets-metal": "Metal furniture sets are bought by the welds and the feet: joints dressed smooth, a finish that does not chip at the edge, glides that protect the floor.",
 "living-room-chairs-and-seating": "Chairs and seating: a pair of 62 in wide armchairs takes a 31 to 41 in coffee table with an 18 in gap and a 24 in walkway, 102 in overall.",
 "office-storage-ornament": "Office storage ornaments are bought by the desk they clear: a footprint that fits the shelf above the monitor and a finish that hides fingerprints.",
 "home-decor-shop": "Décor for the whole room: above an 84 in sofa with a 32 in back, art 30 in tall hangs with an 8 in gap and a centre line at 55 in.",
 "comforter-and-bedding-sets": "Comforter sets are cut to the mattress under them: a queen is 60 by 80 in and a king 76 by 80, plus 2 in of rail a side and 3 in of headboard.",
 "comforter-and-bedding-sets-full": "Full comforter sets are sized for a 54 by 75 in mattress, with a drop deep enough to cover the 2 in rail and still reach past the frame.",
 "blankets-and-throws-weighted": "Weighted blankets are chosen by the sleeper, not the bed: light enough to turn under, with a cover that keeps its mass on the bed all night.",
 "comforter-and-bedding-sets-king": "King bedding is cut for a 76 by 80 in mattress: a comforter has to drop past the rails to cover the box and still leave 30 in of walkway.",
 "pillow-inserts": "Pillow inserts are bought one size up from the cover: enough fill that the corners stay pointed and a loft that still holds by the second year.",
 "bath-and-laundry-bath-textiles": "Bath textiles here are mostly tub pillows, bath rugs and mats rather than towels, in stated sizes from 5.51 to 56 in, with a non-slip backing.",
 "home-d-cor-artificial-and-dried-plants": "Faux and dried plants are read by the stem, not the leaf: a stem with a bend holds its shape, a straight one reads as plastic across the room.",
 "other-smart-home-and-tech": "Smart home and tech pieces are picked on a finish that hides fingerprints by daylight, a shape that does not fight the art beside it, and a size that fits.",
}
Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { id handle } } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) { collection { handle } userErrors { field message } } }"""

ok = err = 0
for h, txt in NEW.items():
    assert len(txt) <= 160, (h, len(txt))
    n = gql(Q, {"h": "handle:" + h})["collections"]["nodes"]
    if not n:
        print("MISS", h); err += 1; continue
    r = gql(UPD, {"input": {"id": n[0]["id"], "seo": {"description": txt}}})
    ue = r["collectionUpdate"]["userErrors"]
    if ue:
        print("ERR", h, ue); err += 1
    else:
        ok += 1
print("updated", ok, "errors", err)
