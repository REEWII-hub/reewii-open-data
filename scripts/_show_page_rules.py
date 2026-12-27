# -*- utf-8 -*-
"""Print, for each data page lacking rw-dp-notes, the sentences that state its rule or assumptions."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query($q: String!) { pages(first: 1, query: $q) { nodes { handle body } } }"""
HANDLES = [x.strip() for x in sys.argv[1:] if x.strip()]
KEYS = ("rule", "assum", "measure", "formula", "calculat", "the number", "we round", "edition", "model")
for h in HANDLES:
    n = gql(Q, {"q": "handle:" + h})["pages"]["nodes"]
    if not n:
        print("### %s MISSING" % h); continue
    b = re.sub(r"<style[\s\S]*?</style>", " ", n[0]["body"] or "")
    paras = re.findall(r"<p[^>]*>([\s\S]*?)</p>", b)
    clean = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in paras]
    print("\n### %s" % h)
    seen = 0
    for c in clean:
        low = c.lower()
        if any(k in low for k in KEYS) and len(c) > 60 and seen < 4:
            print("  ·", c[:320]); seen += 1
