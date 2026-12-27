# -*- utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { collections(first: 5, query: $q) { nodes { handle title } } }"""
want = ["sofas", "beds", "living-room", "bedroom", "furniture", "outdoor", "dining-kitchen", "home-office",
        "chairs", "tables", "decor", "storage", "lighting", "kitchen", "sofa-sets", "bedroom-sets"]
for w in want:
    n = gql(Q, {"q": "handle:" + w})["collections"]["nodes"]
    print(w, "->", [(x["handle"], x["title"]) for x in n] or "MISSING")
