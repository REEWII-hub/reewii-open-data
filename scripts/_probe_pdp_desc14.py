# -*- coding: utf-8 -*-
"""Search a product's descriptionHtml (and compare on a few products) for the 14-day returns block."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($h: String!) { productByHandle(handle: $h) { id handle descriptionHtml } }
"""
for h in sys.argv[1:]:
    d = gql(Q, {"h": h})["productByHandle"]
    if not d:
        print(h, "MISSING")
        continue
    html = d["descriptionHtml"] or ""
    hit = "14 days of delivery" in html
    print("%-32s id=%s len=%d has14=%s" % (h, d["id"].split("/")[-1], len(html), hit))
    if hit:
        i = html.find("14 days of delivery")
        print("   ctx:", re.sub(r"<[^>]+>", " ", html[max(0, i - 300):i + 40])[:340].replace("\n", " "))
