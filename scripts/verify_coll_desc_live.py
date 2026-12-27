# -*- coding: utf-8 -*-
"""线上核验：集合描述 / meta description / 内链是否已渲染。"""
import os, re, urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
TARGETS = [
    ("velvet-sofas", "listed so the size question is settled"),
    ("jewelry-storage", "Jewelry Storage"),
    ("kitchen-islands-carts", "Kitchen Islands"),
    ("ornament-storage", "measurements in the listing, not in a PDF"),
    ("leather-sofas", "described by width, depth and height"),
]
for hd, probe in TARGETS:
    try:
        html = urllib.request.urlopen(urllib.request.Request(
            "https://reewii.com/collections/" + hd, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as ex:
        print("%-24s ERR %s" % (hd, ex))
        continue
    body = html.replace("&amp;", "&")
    m = re.search(r'<meta name="description" content="([^"]{0,200})', html)
    desc_ok = probe in body
    link_ok = "/pages/" in body and "/collections/" in body
    print("%-24s %6dKB | desc %s | meta %s | links %s" % (
        hd, len(html) // 1024, "PASS" if desc_ok else "FAIL", "PASS" if m else "FAIL",
        "PASS" if link_ok else "FAIL"))
    if m:
        print("    meta:", m.group(1)[:120])
