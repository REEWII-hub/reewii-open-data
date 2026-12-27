# -*- coding: utf-8 -*-
"""Dump a page's visible text (style/script stripped), optionally grep filter."""
import io, re, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { id handle title templateSuffix body } } }"""
handle = sys.argv[1]
kw = sys.argv[2] if len(sys.argv) > 2 else ""
d = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]
body = d["body"] or ""
body = re.sub(r"<style[\s\S]*?</style>", " ", body, flags=re.I)
body = re.sub(r"<script[\s\S]*?</script>", " ", body, flags=re.I)
txt = re.sub(r"<[^>]+>", "\n", body)
lines = [re.sub(r"\s+", " ", l).strip() for l in txt.split("\n")]
lines = [l for l in lines if l]
print("id:", d["id"], "| tpl:", d.get("templateSuffix"), "| title:", d["title"], "| lines:", len(lines))
if kw:
    for i, l in enumerate(lines):
        if kw.lower() in l.lower():
            print(i, "|", l[:400])
else:
    print("\n".join(lines[:120]))
