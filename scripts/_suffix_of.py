# -*- coding: utf-8 -*-
"""Print template suffixes for a list of collection handles."""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

handles = sys.argv[1:]
q = """
query($q: String) { collections(first: 60, query: $q) { nodes { handle title templateSuffix } } }
"""
res = gql(q, {"q": " OR ".join("handle:" + h for h in handles)})
by = {n["handle"]: n for n in res["collections"]["nodes"]}
for h in handles:
    n = by.get(h)
    print("%-26s %s" % (h, (n or {}).get("templateSuffix", "MISSING")))
