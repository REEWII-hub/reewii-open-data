# -*- coding: utf-8 -*-
"""Inspect version/cite variants across the remaining page shapes."""
import io, json, re, collections

RAW = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_pages_raw.json"
d = json.load(io.open(RAW, encoding="utf-8"))

pat = re.compile(r"Version <b>([^<]*)</b>")
print("meta Version patterns:")
c = collections.Counter()
for h, b in d.items():
    for m in pat.findall(b):
        c[m] += 1
print(dict(c))

print("\n=== doorway-stair-clearance cite block ===")
m = re.search(r'<div class="rw-d-cite">.*?</div>', d["doorway-stair-clearance"], re.S)
print(m.group(0)[:1200] if m else "none")

print("\n=== sofa-through-door cite block ===")
m = re.search(r'<div class="rw-d-cite">.*?</div>', d["sofa-through-door"], re.S)
print(m.group(0)[:1200] if m else "none")

print("\n=== sofa-through-door meta ===")
m = re.search(r'<div class="rw-d-meta">.*?</div>', d["sofa-through-door"], re.S)
print(m.group(0)[:600] if m else "none")

print("\n=== style tail (sofa-sizes) ===")
i = d["sofa-sizes"].find("</style>")
print(d["sofa-sizes"][i - 380:i + 20])
