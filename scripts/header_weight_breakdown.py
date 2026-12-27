# -*- coding: utf-8 -*-
"""Break the 863 KB header into what is actually expensive."""
import re, urllib.request
from collections import Counter

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=4", headers=UA), timeout=120).read().decode("utf-8", "replace")
i0, i1 = h.find("</head>") + 7, h.find("</header>") + 9
hd = h[i0:i1]
print("header chars:", len(hd))
print("  inline <svg  :", len(re.findall(r"<svg", hd)), "chars", sum(len(m) for m in re.findall(r"<svg.*?</svg>", hd, re.S)))
print("  <img         :", len(re.findall(r"<img", hd)))
print("  <path        :", len(re.findall(r"<path", hd)))
print("  anchors      :", len(re.findall(r"<a\b", hd)))
print("  <li          :", len(re.findall(r"<li\b", hd)))
print("  <details     :", len(re.findall(r"<details", hd)))
print("  <template    :", len(re.findall(r"<template", hd)))
print("  <style       :", len(re.findall(r"<style", hd)), "chars", sum(len(m) for m in re.findall(r"<style[^>]*>.*?</style>", hd, re.S)))
print("  <script      :", len(re.findall(r"<script", hd)))

# how much markup per anchor (attribute bloat indicator)
print("  chars per anchor: %.0f" % (len(hd) / max(1, len(re.findall(r"<a\b", hd)))))

# repeated class strings
cls = Counter(re.findall(r'class="([^"]{10,120})"', hd))
print("\n  top repeated class strings in header:")
for c, k in cls.most_common(8):
    print("   %4dx  %s" % (k, c[:100]))

# repeated inline style attributes
sty = Counter(re.findall(r'style="([^"]{20,})"', hd))
print("\n  inline style attrs:", sum(sty.values()), "unique", len(sty))
for s, k in sty.most_common(5):
    print("   %4dx  %s" % (k, s[:90]))

# sample one mega-menu column
m = re.search(r'<ul[^>]*class="[^"]*mega[^"]*"', hd)
print("\n  first mega ul at:", m.start() if m else None)
if m:
    print(hd[m.start():m.start() + 700].replace("\n", " "))
