# -*- coding: utf-8 -*-
"""列出该商品的所有图片及其原始宽高比，判断哪些会被 16:10 的 cover 容器裁掉。"""
import json
import urllib.request

HANDLE = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
req = urllib.request.Request("https://reewii.com/products/%s.js" % HANDLE, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
d = json.loads(opener.open(req, timeout=60).read().decode("utf-8", "replace"))
print("title:", d["title"])
print("images:", len(d.get("images", [])))
box = 16 / 10
for i, src in enumerate(d.get("images", [])[:20]):
    # 从文件名取尺寸（Shopify 命名带 _1200x1200 之类），否则取原图
    print(" %2d %s" % (i + 1, src.split("?")[0].split("/")[-1]))
