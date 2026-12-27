# -*- coding: utf-8 -*-
"""查商品描述里的图片：先看 body_html 有哪些 img、CSS 是否有裁切。"""
import io
import json
import os
import re
import sys
import urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")

HANDLE = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
req = urllib.request.Request("https://reewii.com/products/%s.js" % HANDLE, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
raw = opener.open(req, timeout=60).read().decode("utf-8", "replace")
data = json.loads(raw)
body = data.get("description", "")
print("product:", data.get("title"))
print("body_html len:", len(body))
imgs = re.findall(r"<img[^>]+>", body, re.I)
print("img tags:", len(imgs))
for t in imgs[:20]:
    src = re.search(r'src="([^"]+)"', t)
    print("  ", src.group(1) if src else t[:120])
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "theme_snapshot", "prod_%s_body.html" % HANDLE[:24])
os.makedirs(os.path.dirname(out), exist_ok=True)
with io.open(out, "w", encoding="utf-8") as f:
    f.write(body)
print("\nbody saved ->", out)
