# -*- coding: utf-8 -*-
"""Dump a page's body (plain-ish) by handle, for audit/reuse."""
import io, json, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) { pages(first: 1, query: $q) { nodes { id handle title templateSuffix body } } }"""

handle = sys.argv[1]
d = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]
print("id:", d["id"], "| tpl:", d.get("templateSuffix"), "| title:", d["title"], "| body chars:", len(d["body"] or ""))
txt = re.sub(r"<[^>]+>", " ", d["body"] or "")
txt = re.sub(r"\s+", " ", txt)
print(txt[:4000])
