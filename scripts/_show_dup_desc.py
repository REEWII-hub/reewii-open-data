# -*- utf-8 -*-
"""Print title + description for duplicate-description collections."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

H = ["platform-beds-queen", "platform-beds-king", "bedroom-furniture-sets", "bedroom-furniture-sets-full",
     "artificial-plants-and-trees-greenery", "wind-chimes-and-bells-chime", "wine-racks-and-cabinets",
     "storage-cabinets-and-lockers-wall", "dining-tables-rectangular", "coffee-tables-mdf",
     "industrial-and-area-lights-bay", "industrial-and-area-lights-street",
     "security-and-flood-lights-flood", "security-and-flood-lights-exit",
     "sectional-sofas", "sofas-and-loveseats-wood", "furniture-sets-metal", "living-room-chairs-and-seating",
     "office-storage-ornament", "home-decor-shop", "comforter-and-bedding-sets", "comforter-and-bedding-sets-full",
     "blankets-and-throws-weighted", "comforter-and-bedding-sets-king", "pillow-inserts",
     "bath-and-laundry-bath-textiles", "home-d-cor-artificial-and-dried-plants", "other-smart-home-and-tech"]
Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { handle title seo { description } ab: metafield(namespace: "custom", key: "answer_block") { value } } } }"""
for h in H:
    n = gql(Q, {"h": "handle:" + h})["collections"]["nodes"]
    if not n:
        print("MISS", h); continue
    c = n[0]
    d = ((c.get("seo") or {}).get("description") or "")
    ab = ((c.get("ab") or {}).get("value") or "")
    print("=" + c["handle"])
    print("  T:", c["title"])
    print("  D:", len(d), d)
    print("  AB:", ab[:150])
