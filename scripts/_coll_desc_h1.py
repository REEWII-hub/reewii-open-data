# -*- coding: utf-8 -*-
"""Show whether a collection description carries an <h1>, and its head text."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { collections(first: 1, query: $q) { nodes { id title templateSuffix descriptionHtml } } }"""
for h in sys.argv[1:]:
    nodes = gql(Q, {"q": "handle:%s" % h})["collections"]["nodes"]
    if not nodes:
        print("%-16s NOT FOUND" % h); continue
    c = nodes[0]
    html = c.get("descriptionHtml") or ""
    h1 = re.findall(r"<h1[\s>][\s\S]{0,120}", html, flags=re.I)
    print("%-16s tpl=%-18s len=%5d h1=%d" % (h, c.get("templateSuffix"), len(html), len(h1)))
    for x in h1:
        print("    ", re.sub(r"\s+", " ", x)[:110])
    if html and not h1:
        print("     head:", re.sub(r"<[^>]+>", " ", html)[:90].strip())
