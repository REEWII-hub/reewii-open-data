# -*- utf-8 -*-
"""Probe: does a plain ASCII title persist on this product? Also try removing quotes."""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
H = sys.argv[1]
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
for t in ['Probe With 18.00" x H33.00', "Probe With 30'' Vanity"]:
    w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]
    back = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]["seo"]["title"]
    print("set %-34r -> userErrors %s | live %r" % (t, w["userErrors"], back))
