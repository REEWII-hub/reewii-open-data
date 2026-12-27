# -*- coding: utf-8 -*-
"""Version-token histogram + cite-block shape across dataset pages."""
import io, json, re, collections

RAW = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_pages_raw.json"
d = json.load(io.open(RAW, encoding="utf-8"))
VER = re.compile(r"v(\d+\.\d+\.\d+)")
tot = collections.Counter()
for h, b in d.items():
    vs = VER.findall(b)
    tot.update(vs)
    c = collections.Counter(vs)
    print("%-32s %6d  cite-blocks=%d  %s" % (h, len(b), b.count('class="rw-d-cite"'), dict(c)))
print("\nGLOBAL:", dict(tot.most_common()))
print("\n--- sample cite block (sofa-sizes) ---")
m = re.search(r'<div class="rw-d-cite">.*?</div>', d["sofa-sizes"], re.S)
print(m.group(0)[:1600] if m else "none")
print("\n--- sample meta line (sofa-sizes) ---")
m = re.search(r'<div class="rw-d-meta">.*?</div>', d["sofa-sizes"], re.S)
print(m.group(0)[:800] if m else "none")
print("\n--- sample head (sofa-sizes) from <div class=\"rw-d\"> ---")
i = d["sofa-sizes"].find('<div class="rw-d"')
print(d["sofa-sizes"][i:i + 1400])
