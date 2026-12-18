# -*- coding: utf-8 -*-
import re, urllib.request, urllib.error

proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

TARGETS = [
    ("Netlify mirror", "https://reewii-open-data-explorer.netlify.app/"),
    ("GitHub Pages mirror", "https://reewii-hub.github.io/reewii-open-data/"),
    ("HF Space static", "https://reewii-reewii-open-data-explorer.static.hf.space/index.html"),
    ("dev.to post 1", "https://dev.to/reewii_open_data"),
    ("Hashnode blog", "https://reewiidata.hashnode.dev/"),
]

for name, url in TARGETS:
    try:
        r = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        with op.open(r, timeout=60) as resp:
            html = resp.read().decode("utf-8", "replace")
    except Exception as e:
        print(f"{name}: ERR {type(e).__name__}")
        continue
    anchors = re.findall(r"<a\b[^>]*>", html)
    total = len(anchors)
    dofollow = [a for a in anchors if "reewii.com" in a and "nofollow" not in a.lower()]
    nofollow = [a for a in anchors if "reewii.com" in a and "nofollow" in a.lower()]
    print(f"== {name} ({len(html)} bytes)")
    print(f"   anchors={total}  reewii.com dofollow={len(dofollow)}  nofollow={len(nofollow)}")
    for a in (dofollow[:2] or nofollow[:2]):
        print("   sample:", a[:160])
