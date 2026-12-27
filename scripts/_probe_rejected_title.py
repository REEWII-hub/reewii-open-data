# -*- utf-8 -*-
"""Probe the 182 products whose seo.title reads back null: is any write shape accepted?"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { products(first: 1, query: $q) { nodes { id handle title status productType vendor seo { title } } } }"""
M1 = """mutation($id: ID!, $t: String!, $title: String!) { productUpdate(product: {id: $id, title: $title, seo: {title: $t}}) {
  product { title seo { title } } userErrors { field message } } }"""
M2 = """mutation($id: ID!, $t: String!) { productUpdate(product: {id: $id, seo: {title: $t, description: $t}}) {
  product { seo { title description } } userErrors { field message } } }"""
H = "white-4-shelves-storage-cabinet"
r = gql(Q, {"q": "handle:" + H})["products"]["nodes"][0]
print("status", r["status"], "| type", r.get("productType"), "| vendor", r.get("vendor"))
print("title", r["title"])
w = gql(M1, {"id": r["id"], "t": "White 4 Shelves Storage Cabinet, 4-Tier Freestanding", "title": r["title"]})["productUpdate"]
print("with title in same call ->", repr(w["product"]["seo"]["title"]), w["userErrors"])
w2 = gql(M2, {"id": r["id"], "t": "White 4 Shelves Storage Cabinet, 4-Tier Freestanding"})["productUpdate"]
print("with description too ->", repr(w2["product"]["seo"]["title"]), w2["userErrors"])
