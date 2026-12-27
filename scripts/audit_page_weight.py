# -*- coding: utf-8 -*-
"""Where do the 1.1MB of a data page come from? Bucket the HTML by tag type."""
import re, ssl, urllib.request
from collections import Counter

P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(urllib.request.ProxyHandler(P), urllib.request.HTTPSHandler(context=ctx))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}

url = "https://reewii.com/pages/mattress-sizes"
html = OP.open(urllib.request.Request(url, headers=UA), timeout=90).read().decode("utf-8", "ignore")
print("total bytes:", len(html.encode()))

# scripts
scripts = re.findall(r"<script([^>]*)>(.*?)</script>", html, re.S)
sizes = []
for attrs, body in scripts:
    sizes.append((len(body.encode()), attrs.strip()[:90]))
sizes.sort(reverse=True)
print("\ntop script blocks:")
for s, a in sizes[:10]:
    print("  %8d  %s" % (s, a))
print("  scripts total:", sum(s for s, _ in sizes))

# inline svg
svg = sum(len(m.encode()) for m in re.findall(r"<svg.*?</svg>", html, re.S))
print("\ninline svg total:", svg)

# drawer menu region
m = re.search(r'class="[^"]*drawer-menu[^"]*"', html)
print("has drawer-menu:", bool(m))

# count img tags and their src lengths
imgs = re.findall(r"<img[^>]*>", html)
print("img tags:", len(imgs), "bytes:", sum(len(i.encode()) for i in imgs))

# repetitive mega menu blocks
for pat in ("drawer-menu-lv1", "rw-d-mirrorlist", "predictive-search", "header__menu", "menu-drawer"):
    print("%-20s occurrences: %d" % (pat, html.count(pat)))
