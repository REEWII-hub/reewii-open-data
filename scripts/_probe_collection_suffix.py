# -*- coding: utf-8 -*-
"""Query templateSuffix for the collections whose H1 regex count was 0."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

handles = """outdoor outdoor-patio-furniture bedroom furniture dining-room living-room sofas
big-sale new-year-2027 christmas christmas-decor gifts-shop tables office outdoor-supplies
lighting storage beds decor kids chairs bedding-essentials bedroom-furniture bed-linen
sofas-by-size sofas-by-material sofas-by-type cushions-throws home-organisation home-wall-decor
garden-decor kids-furniture bed-bedside-table-sets""".split()

q = """
query($h: String) {
  collections(first: 50, query: $h) {
    nodes { handle title templateSuffix }
  }
}
"""
res = gql(q, {"h": " OR ".join("handle:" + h for h in handles)})
nodes = res["collections"]["nodes"]
by = {n["handle"]: n for n in nodes}
for h in handles:
    n = by.get(h)
    if not n:
        print(f"{h}\tMISSING")
    else:
        print(f"{h}\tsuffix={n['templateSuffix']}")
