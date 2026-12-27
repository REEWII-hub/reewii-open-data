# -*- coding: utf-8 -*-
"""Measure each product image's aspect ratio and how much a 16:10 cover box crops."""
import io
import json
import urllib.request

HANDLE = "s-9-piece-bakeware-set-nonstick-baking-pans-set-for-oven-muffin-pan-ca-b-0h69ln4y9"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
req = urllib.request.Request("https://reewii.com/products/%s.js" % HANDLE, headers={
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"})
d = json.loads(opener.open(req, timeout=60).read().decode("utf-8", "replace"))

from PIL import Image

BOX = 16 / 10
print("%-2s %-34s %10s %8s %8s  %s" % ("#", "file", "pixels", "ratio", "vs 16:10", "crop"))
for i, src in enumerate(d["images"], 1):
    base = src.split("?")[0]
    url = "https:" + base if base.startswith("//") else base
    try:
        buf = opener.open(urllib.request.Request(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}), timeout=60).read()
    except Exception as e:
        print(i, base.split("/")[-1], "ERR", e)
        continue
    im = Image.open(io.BytesIO(buf))
    w, h = im.size
    r = w / h
    if r > BOX:
        crop = "left+right cropped %.0f%%" % ((1 - BOX / r) * 50)
    elif r < BOX:
        crop = "top+bottom cropped %.0f%%" % ((1 - r / BOX) * 50)
    else:
        crop = "no crop"
    print("%-2d %-34s %5dx%-5d %7.2f %8.2f  %s" % (i, base.split("/")[-1][:34], w, h, r, r - BOX, crop))
