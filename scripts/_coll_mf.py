# -*- utf-8 -*-
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($h: String!) { collections(first: 1, query: $h) { nodes { id handle title metafields(first: 20) { nodes { namespace key type value } } } } }"""
for h in ["handle:furniture", "handle:outdoor", "handle:decor"]:
    n = gql(Q, {"h": h})["collections"]["nodes"][0]
    print(n["handle"], n["id"])
    for m in n["metafields"]["nodes"]:
        print("   ", m["namespace"], m["key"], m["type"], (m["value"] or "")[:60])

D = """query { metafieldDefinitions(first: 25, ownerType: COLLECTION) { nodes { namespace key name type { name } } } }"""
print("definitions:")
for d in gql(D)["metafieldDefinitions"]["nodes"]:
    print("   ", d["namespace"], d["key"], d["type"]["name"])
