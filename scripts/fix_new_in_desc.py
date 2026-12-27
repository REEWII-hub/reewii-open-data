# -*- utf-8 -*-
"""Set a longer meta description for the one collection still under 70 characters."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

H = "new-in"
D = ("New in at ReeWii: 414 freshly added pieces across furniture, decor and small parts, newest first. "
     "Free US shipping on every order, 30-day returns.")
Q = """query { collections(first: 3, query: "handle:%s") { nodes { id handle seo { title description } } } }""" % H
UPD = """mutation($input: CollectionUpdateInput!) { collectionUpdate(collection: $input) {
  collection { handle seo { title description } } userErrors { field message } } }"""
d = gql(Q, {})["collections"]["nodes"][0]
print("before:", d["seo"]["title"], "|", d["seo"]["description"])
if "--apply" in sys.argv:
    inp = {"id": d["id"], "seo": {"title": d["seo"]["title"], "description": D}}
    r = gql(UPD, {"input": inp})
    print(r["collectionUpdate"]["userErrors"])
    print("after:", r["collectionUpdate"]["collection"]["seo"])
