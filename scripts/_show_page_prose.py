# -*- utf-8 -*-
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { handle body } } }"""
for h in sys.argv[1:]:
    b = gql(Q, {"q": "handle:" + h})["pages"]["nodes"][0]["body"]
    b = re.sub(r"<style[\s\S]*?</style>", " ", b)
    txt = re.sub(r"<[^>]+>", " ", b)
    txt = re.sub(r"\s+", " ", txt).strip()
    print("===", h, len(b))
    print(txt[:1000])
    print("--- headings:", re.findall(r"<h2>(.*?)</h2>", b))
