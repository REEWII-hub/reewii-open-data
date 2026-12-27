# -*- coding: utf-8 -*-
import csv, io, re, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-ga4-ai-landing-pages-2026-12-20.csv"
hs = []
for r in csv.DictReader(io.open(SRC, encoding="utf-8-sig")):
    if r["type"] in ("product", "pdp_in_collection"):
        m = re.search(r"/products/([^/?#]+)", r["landing_page"])
        if m and m.group(1) not in hs:
            hs.append(m.group(1))
for h in hs[:8]:
    print(h)
