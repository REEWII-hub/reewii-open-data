# -*- utf-8 -*-
"""Bisect the exact failing title."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle seo { title } } } }"""
UPD = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t}}) {
  product { seo { title } } userErrors { field message } } }"""
H = "30-bathroom-vanity-without-top-sink-modern-bathroom-storage-cabinet-with-2-drawers-1065585"
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
CAND = ['30\'\' Bathroom Vanity Without Top Sink', 'Bathroom Vanity Without Top Sink, W18.00" x H33.00',
        '30\'\' Bathroom Vanity Without Top Sink, W18.00"', 'Bathroom Vanity, W18.00" x H33.00',
        '30 in Bathroom Vanity Without Top Sink, W18.00" x H33.00', '30\'\' Bathroom Vanity, W18 x H33']
for t in CAND:
    w = gql(UPD, {"id": r["id"], "t": t})["productUpdate"]["product"]["seo"]["title"]
    print("OK" if w == t else "NULL", repr(t))
