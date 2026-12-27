# -*- coding: utf-8 -*-
"""Dump the biggest duplicated svg shapes on a PDP with surrounding context."""
import re, hashlib, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
U = "https://reewii.com/products/wide-dresser-for-bedroom-8-drawer-chest-of-drawers-black-wood-grain-39-4w-x-11-8d-x-30-4h-fsc-certified-wood-assembly"
req = urllib.request.Request(U, headers={"User-Agent": UA})
h = urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")
svgs = [(m.start(), m.group(0)) for m in re.finditer(r"<svg.*?</svg>", h, re.S)]
groups = {}
for pos, s in svgs:
    key = hashlib.md5(re.sub(r'\s+', ' ', s).encode()).hexdigest()[:10]
    groups.setdefault(key, []).append((pos, s))
top = sorted(groups.values(), key=lambda v: -sum(len(s) for _, s in v))[:6]
for i, v in enumerate(top):
    pos, s = v[0]
    print("=" * 70)
    print("[%d] count=%d len=%d" % (i, len(v), len(s)))
    print("BEFORE:", re.sub(r"\s+", " ", h[max(0, pos - 220):pos])[-220:])
    print("AFTER :", re.sub(r"\s+", " ", h[pos + len(s):pos + len(s) + 160]))
    if len(s) <= 1600:
        print("SVG   :", re.sub(r"\s+", " ", s))
    else:
        print("SVGHEAD:", re.sub(r"\s+", " ", s)[:400])
