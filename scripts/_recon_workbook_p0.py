# -*- coding: utf-8 -*-
"""Reconcile the uploaded workbook's P0 findings against the live site (via Firecrawl + GitHub API)."""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firecrawl

KEY = firecrawl.load_key()
PROXY = "http://127.0.0.1:7890"


def scrape(url):
    r, err = firecrawl.call("/v2/scrape", {"url": url, "formats": ["markdown"], "onlyMainContent": False}, False, KEY)
    if err:
        return "ERR " + err
    return (r.get("data") or {}).get("markdown") or ""


def show(name, md, pats):
    print("\n=== %s" % name)
    if md.startswith("ERR"):
        print(md)
        return
    for p in pats:
        hits = [m.start() for m in re.finditer(p, md, re.I)]
        print("  pat %-28s hits=%d" % (p, len(hits)))
        for i in hits[:2]:
            print("     ...", md[max(0, i - 90):i + 110].replace("\n", " "))


ship = scrape("https://reewii.com/policies/shipping-policy")
show("shipping policy", ship, [r"free shipping", r"\$\s?8", r"over \$", r"minimum", r"1.3", r"3.7"])

refund = scrape("https://reewii.com/policies/refund-policy")
show("refund policy", refund, [r"30.day", r"14.day", r"free return"])

pdp = scrape("https://reewii.com/products/reewii-chaise-lounge")
show("chaise PDP", pdp, [r"14.day", r"30.day", r"return"])

fcd = scrape("https://reewii.com/pages/furniture-clearance-dimensions")
show("clearance dataset page", fcd, [r"v2\.4\.0", r"v2\.2\.0", r"\b24\b", r"\b25\b", r"287", r"275"])

# GitHub repo metadata
req = urllib.request.Request("https://api.github.com/repos/REEWII-hub/reewii-open-data",
                             headers={"User-Agent": "reewii-audit"})
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))
try:
    gh = json.loads(op.open(req, timeout=60).read())
    print("\n=== GitHub repo")
    print("  name:", gh.get("name"))
    print("  description:", gh.get("description"))
    print("  homepage:", gh.get("homepage"))
    print("  topics:", gh.get("topics"))
    print("  pushed_at:", gh.get("pushed_at"))
except Exception as e:
    print("\n=== GitHub repo ERR", e)
