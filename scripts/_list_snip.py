# -*- utf-8 -*-
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 250) { nodes { filename } } } }"""
ns = [n["filename"] for n in gql(Q)["theme"]["files"]["nodes"]]
print(len(ns))
print([f for f in ns if "faq" in f.lower()])
print([f for f in ns if f.startswith("snippets/rw-")])
