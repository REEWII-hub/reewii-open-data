# -*- coding: utf-8 -*-
"""Inspect structure of a dataset page: head area, doi mentions, json-ld."""
import io, json, re

RAW = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_pages_raw.json"
d = json.load(io.open(RAW, encoding="utf-8"))
b = d["furniture-clearance-dimensions"]
print("chars", len(b))
lines = b.split("\n")
print("---- first 34 lines ----")
for i, ln in enumerate(lines[:34]):
    print("%3d| %s" % (i, ln[:190]))
print("---- doi contexts ----")
for m in re.finditer(r"25243603", b):
    s = max(0, m.start() - 260)
    print("...", b[s:m.end() + 160].replace("\n", " ")[:420], "...\n")
print("---- json-ld tags ----")
for m in re.finditer(r'<script type="application/ld\+json">(.{0,120})', b):
    print("LD:", m.group(1)[:120].replace("\n", " "))
print("---- faq? ----", b.count("FAQPage"), "| dataset type:", b.count("Dataset"), "| ld+json:", b.count("ld+json"))
