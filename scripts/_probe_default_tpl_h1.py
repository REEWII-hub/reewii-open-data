# -*- coding: utf-8 -*-
"""Find default-template (suffix empty) collections and check their H1 markup."""
import io, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))

q = """
query { collections(first: 40) { nodes { handle templateSuffix } } }
"""
nodes = gql(q)["collections"]["nodes"]
defaults = [n for n in nodes if not n["templateSuffix"]][:3]
print("default-template samples:", [n["handle"] for n in defaults])
for n in defaults:
    html = OPENER.open(urllib.request.Request(
        "https://reewii.com/collections/%s?cb=9911" % n["handle"], headers=UA), timeout=45).read().decode("utf-8", "replace")
    print("  %-18s h1=%d h2=%d chero=%s banner=%s" % (
        n["handle"], len(re.findall(r"<h1[\s>]", html)), len(re.findall(r"<h2[\s>]", html)),
        "rw-chero__title" in html, "main-collection-banner" in html or "collection-title" in html))
