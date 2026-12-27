# -*- utf-8 -*-
"""Isolate which character Shopify rejects in seo.title."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
H = "30-bathroom-vanity-without-top-sink-modern-bathroom-storage-cabinet-with-2-drawers-1065585"
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
for t in ['Vanity 18.00" wide', "Vanity 30'' tall", 'Vanity "quoted"', "Vanity 30 inch tall"]:
    w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]["product"]["seo"]["title"]
    print("%-24r -> %r" % (t, w))
