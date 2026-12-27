# -*- utf-8 -*-
"""Restore the 28 seo titles that a description-only update wiped.

collectionUpdate replaces the whole seo object, so sending only seo.description sets
seo.title to empty. Every later write must send both fields.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

HANDLES = ["platform-beds-queen", "platform-beds-king", "bedroom-furniture-sets", "bedroom-furniture-sets-full",
           "artificial-plants-and-trees-greenery", "wind-chimes-and-bells-chime", "wine-racks-and-cabinets",
           "dining-tables-rectangular", "industrial-and-area-lights-bay", "security-and-flood-lights-flood",
           "industrial-and-area-lights-street", "security-and-flood-lights-exit", "sectional-sofas",
           "sofas-and-loveseats-wood", "coffee-tables-mdf", "furniture-sets-metal", "office-storage-ornament",
           "storage-cabinets-and-lockers-wall", "comforter-and-bedding-sets", "blankets-and-throws-weighted",
           "comforter-and-bedding-sets-king", "comforter-and-bedding-sets-full", "pillow-inserts",
           "bath-and-laundry-bath-textiles", "home-decor-shop", "home-d-cor-artificial-and-dried-plants",
           "living-room-chairs-and-seating", "other-smart-home-and-tech"]

# hand-tuned so each title keeps the qualifier that made it distinct in the first place
OVERRIDE = {
    "home-decor-shop": "Home Decor Accents, Wall Art & Mirrors | ReeWii",
    "home-d-cor-artificial-and-dried-plants": "Artificial & Dried Plants, Faux Stems | ReeWii",
    "other-smart-home-and-tech": "Smart Home Devices & Home Tech | ReeWii",
    "bath-and-laundry-bath-textiles": "Bath Textiles, Bath Rugs & Mats | ReeWii",
    "living-room-chairs-and-seating": "Living Room Chairs & Accent Seating | ReeWii",
    "office-storage-ornament": "Office Storage & Desk Ornaments | ReeWii",
    "storage-cabinets-and-lockers-wall": "Wall Storage Cabinets & Lockers | ReeWii",
    "furniture-sets-metal": "Metal Furniture Sets, Living Room | ReeWii",
    "sofas-and-loveseats-wood": "Wood Frame Sofas & Loveseats | ReeWii",
    "sectional-sofas": "Sectional Sofas, L-Shaped & Modular | ReeWii",
    "security-and-flood-lights-exit": "Exit & Egress Lights | ReeWii",
    "security-and-flood-lights-flood": "Security Flood Lights, Outdoor | ReeWii",
    "industrial-and-area-lights-street": "Street & Area Lights, Parking & Path | ReeWii",
    "industrial-and-area-lights-bay": "Industrial Bay Lights & High Bay | ReeWii",
    "coffee-tables-mdf": "MDF Coffee Tables, Engineered Wood | ReeWii",
    "dining-tables-rectangular": "Rectangular Dining Tables | ReeWii",
    "wine-racks-and-cabinets": "Wine Racks & Bar Cabinets | ReeWii",
    "wind-chimes-and-bells-chime": "Wind Chimes & Bells, Outdoor Chime | ReeWii",
    "artificial-plants-and-trees-greenery": "Artificial Plants & Faux Trees | ReeWii",
    "bedroom-furniture-sets-full": "Bedroom Furniture Sets, Full Size | ReeWii",
    "bedroom-furniture-sets": "Bedroom Furniture Sets, Bed & Storage | ReeWii",
    "platform-beds-king": "Platform Beds, King Size | ReeWii",
    "platform-beds-queen": "Platform Beds, Queen Size | ReeWii",
    "comforter-and-bedding-sets": "Comforter & Bedding Sets | ReeWii",
    "comforter-and-bedding-sets-full": "Comforter Sets, Full Size | ReeWii",
    "comforter-and-bedding-sets-king": "Comforter Sets, King Size | ReeWii",
    "blankets-and-throws-weighted": "Weighted Blankets & Throws | ReeWii",
    "pillow-inserts": "Pillow Inserts & Cushion Fillers | ReeWii",
}
Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { id handle title seo { title description } } } }"""
UPD = """mutation($input: CollectionInput!) { collectionUpdate(input: $input) { collection { handle seo { title description } } userErrors { field message } } }"""

ok = err = 0
for h in HANDLES:
    c = gql(Q, {"h": "handle:" + h})["collections"]["nodes"][0]
    t = OVERRIDE.get(h) or ("%s | ReeWii" % c["title"])
    assert len(t) <= 60, (h, len(t), t)
    d = ((c.get("seo") or {}).get("description") or "").strip()
    r = gql(UPD, {"input": {"id": c["id"], "seo": {"title": t, "description": d}}})
    ue = r["collectionUpdate"]["userErrors"]
    if ue:
        print("ERR", h, ue); err += 1
    else:
        got = r["collectionUpdate"]["collection"]["seo"]
        if got["title"] != t or got["description"] != d:
            print("MISMATCH", h, got); err += 1
        else:
            ok += 1
print("restored", ok, "errors", err)
