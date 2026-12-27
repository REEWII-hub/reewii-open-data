# -*- coding: utf-8 -*-
"""Inspect a product's metafields to find the 14-day returns block source."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

q = """
query($h: String!) {
  productByHandle(handle: $h) {
    id title
    metafields(first: 40) { nodes { namespace key type value } }
  }
}
"""
d = gql(q, {"h": "reewii-chaise-lounge"})["productByHandle"]
print("product:", d["title"])
for m in d["metafields"]["nodes"]:
    v = str(m["value"])[:200].replace("\n", " ")
    if "14" in v or "return" in v.lower() or "ship" in v.lower():
        print("  HIT", m["namespace"] + "." + m["key"], "|", m["type"], "|", v)
    else:
        print("     ", m["namespace"] + "." + m["key"], "|", m["type"], "| len", len(str(m["value"])))
