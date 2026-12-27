# -*- coding: utf-8 -*-
"""Print every v1.0.0 context for a few pages, to design exact replace rules."""
import io, json, re

RAW = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_pages_raw.json"
d = json.load(io.open(RAW, encoding="utf-8"))
for h in ("furniture-clearance-dimensions", "sofa-sizes", "kitchen-island-aisle-width"):
    b = d[h]
    print("\n==========", h)
    for i, m in enumerate(re.finditer(r"v1\.0\.0", b)):
        s = max(0, m.start() - 110)
        print(" %d| ...%s..." % (i, b[s:m.end() + 90].replace("\n", "\u23ce")))
