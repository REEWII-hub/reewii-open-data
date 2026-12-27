# -*- coding: utf-8 -*-
"""Verify collection H1s through Firecrawl scrape (bypasses our IP rate limit)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import firecrawl

key = firecrawl.load_key()
for h in sys.argv[1:]:
    r, err = firecrawl.call("/v2/scrape", {
        "url": "https://reewii.com/collections/%s" % h,
        "formats": ["markdown"], "onlyMainContent": False}, False, key)
    if err:
        print("%-20s FAIL %s" % (h, err))
        continue
    d = r.get("data") or {}
    md = d.get("markdown") or ""
    h1 = [l.strip("# ").strip() for l in md.splitlines() if l.startswith("# ")]
    print("%-20s chars=%-7d h1_lines=%d first=%s" % (h, len(md), len(h1), (h1[0][:60] if h1 else "-")))
    if len(h1) != 1:
        print("   h1 list:", [x[:50] for x in h1[:5]])
