# -*- coding: utf-8 -*-
"""Look inside the heaviest homepage sections: what makes them big, and how many
collections they will emit when rendered."""
import io, json, re, collections

J = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\index.json.now",
                      encoding="utf-8"))

KEYS = ["collist_showcase_m1cOUN", "collist_brand_RtHanJ", "section_items_list_ieLDNU",
        "section_collections_list_q6CY83", "section_items_list_k9Pe4U"]

for k in KEYS:
    s = J["sections"][k]
    print("=" * 78)
    print(k, "|", s.get("type"))
    for name, val in (s.get("settings") or {}).items():
        if isinstance(val, str) and len(val) > 60:
            print("  setting %-28s len=%-6d %s" % (name, len(val), val[:80].replace("\n", " ")))
        elif isinstance(val, (list, dict)):
            print("  setting %-28s %s len=%d" % (name, type(val).__name__, len(val)))
    for bid, blk in (s.get("blocks") or {}).items():
        sz = len(json.dumps(blk, ensure_ascii=False))
        print("  block %-24s %-26s %6d B" % (bid, blk.get("type"), sz))
        for name, val in (blk.get("settings") or {}).items():
            if isinstance(val, str) and len(val) > 40:
                print("     .%-26s len=%-5d %s" % (name, len(val), val[:70].replace("\n", " ")))
