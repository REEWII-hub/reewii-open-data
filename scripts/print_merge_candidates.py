# -*- coding: utf-8 -*-
"""Print the product lists we need to judge the mislabelled / ambiguous collections."""
import io, json, os

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
f = json.load(io.open(os.path.join(DIST, "merge-facts.json"), encoding="utf-8"))

for h in ["japandi-home-office-desks", "traditional-home-office-furniture"]:
    print("\n=== " + h)
    for p in f["collections"][h]["products"]["nodes"][:10]:
        print("   %-8s | %s" % (p["productType"][:8], p["title"][:88]))

for h in ["paper-towels", "holiday-for-kids"]:
    print("\n=== %s (%d items)" % (h, f["collections"][h]["productsCount"]["count"]))
    for p in f["collections"][h]["products"]["nodes"]:
        print("   %-26s | %s" % (p["productType"][:26], p["title"][:84]))

print("\n=== new-year-2027")
for p in f["collections"]["new-year-2027"]["products"]["nodes"]:
    print("   %-26s | %s" % (p["productType"][:26], p["title"][:84]))
