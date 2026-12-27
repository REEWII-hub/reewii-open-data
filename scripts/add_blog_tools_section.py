# -*- utf-8 -*-
"""Add the blog sizing-tools section to templates/article.json (idempotent)."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PATH = "theme_snapshot/pdp/templates__article.json"
raw = io.open(PATH, encoding="utf-8").read()
body = raw[raw.index("*/") + 2:] if raw.lstrip().startswith("/*") else raw
d = json.loads(body)

if "rw_blog_tools" in d["sections"]:
    print("already present")
    raise SystemExit(0)

d["sections"]["rw_blog_tools"] = {
    "type": "rw-blog-tools",
    "blocks": {
        "t1": {"type": "tool", "settings": {"label": "Calculator", "title": "Doorway fit calculator",
               "desc": "Pass or fail for your piece, the narrowest door that still clears it, what a tilt buys, and the pivot circle.", "url": "/pages/doorway-fit-calculator"}},
        "t2": {"type": "tool", "settings": {"label": "Calculator", "title": "Sofa size calculator",
               "desc": "Seat count, room width and clearance turned into one recommended sofa size.", "url": "/pages/sofa-size-calculator"}},
        "t3": {"type": "tool", "settings": {"label": "Calculator", "title": "Rug size calculator",
               "desc": "Standard rug sizes matched to your sofa, bed or dining table footprint.", "url": "/pages/rug-size-calculator"}},
        "t4": {"type": "tool", "settings": {"label": "Dataset", "title": "Doorway and stair clearance data",
               "desc": "12 measured moves through 30, 32, 34 and 36 in openings, free to download.", "url": "/pages/doorway-stair-clearance"}},
    },
    "block_order": ["t1", "t2", "t3", "t4"],
    "settings": {"heading": "Sizing tools that answer this in numbers",
                 "intro": "Every clearance question on this blog has a calculator behind it. Measure once, then check before you buy."},
}
d["order"].append("rw_blog_tools")

out = io.open(PATH, "w", encoding="utf-8", newline="\n")
out.write(json.dumps(d, ensure_ascii=False, indent=2))
out.close()
print("sections:", d["order"])
