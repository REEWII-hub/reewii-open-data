# -*- utf-8 -*-
import json, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
hs = []
for o in json.load(io.open("dist/coll_faq_dup_now.json", encoding="utf-8")):
    if o["size"] >= 2:
        hs += [x["handle"] for x in o["handles"]]
Q = """query($q: String!) { collections(first: 3, query: $q) { nodes { handle title productsCount { count } } } }"""
for h in hs:
    d = gql(Q, {"q": "handle:" + h})["collections"]["nodes"][0]
    print("%-28s | %-46s | %d" % (d["handle"], d["title"][:46], d["productsCount"]["count"]))
