# -*- coding: utf-8 -*-
"""Check whether the bulk description update landed (30 days instead of 14)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($h: String!) { productByHandle(handle: $h) { descriptionHtml } }
"""
for h in sys.argv[1:]:
    d = gql(Q, {"h": h})["productByHandle"]
    html = (d or {}).get("descriptionHtml") or ""
    print("%-30s has14=%-5s has30=%s" % (h, "within 14 days" in html, "within 30 days" in html))
