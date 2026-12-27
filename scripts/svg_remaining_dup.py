# -*- coding: utf-8 -*-
"""Measure remaining inline svg duplication on a PDP and a content page."""
import re, hashlib, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
URLS = {
    "PDP": "https://reewii.com/products/wide-dresser-for-bedroom-8-drawer-chest-of-drawers-black-wood-grain-39-4w-x-11-8d-x-30-4h-fsc-certified-wood-assembly",
    "blog": "https://reewii.com/blogs/news",
    "page": "https://reewii.com/pages/open-data",
}
for label, u in URLS.items():
    try:
        req = urllib.request.Request(u, headers={"User-Agent": UA})
        h = urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print(label, "ERR", e)
        continue
    svgs = re.findall(r"<svg.*?</svg>", h, re.S)
    groups = {}
    for s in svgs:
        key = hashlib.md5(re.sub(r'\s+', ' ', s).encode()).hexdigest()[:10]
        groups.setdefault(key, []).append(len(s))
    total = sum(len(s) for s in svgs)
    dup = sum(sum(v) - max(v) for v in groups.values())
    top = sorted(groups.items(), key=lambda kv: -sum(kv[1]))[:6]
    print("=" * 70)
    print("%-5s chars=%d svg=%d unique=%d svgchars=%d dupchars=%d" % (label, len(h), len(svgs), len(groups), total, dup))
    for k, v in top:
        print("   x%-3d each=%d total=%d" % (len(v), max(v), sum(v)))
