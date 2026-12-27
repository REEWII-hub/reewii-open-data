# -*- coding: utf-8 -*-
"""Cluster the header anchors by panel to see which panel holds the bulk."""
import io, re
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_live.html",
            encoding="utf-8").read()
head = re.search(r"<header.*?</header>", h, re.S).group(0)
# split on panel boundaries
parts = re.split(r'(?=<div[^>]*class="[^"]*(?:drawer-menu__sub-panel|mega-menu__panel)[^"]*")', head)
print("chunks:", len(parts))
for k, seg in enumerate(parts):
    a = len(re.findall(r"<a\s", seg))
    col = len(re.findall(r'href="/collections/', seg))
    title = re.search(r'<p class="h5">([^<]{1,40})</p>', seg)
    if a > 5:
        print("chunk %2d  anchors %3d  collections %3d  panel-title %-28s chars %6d" % (
            k, a, col, (title.group(1) if title else "-"), len(seg)))
print("\ntotal anchors in header:", len(re.findall(r"<a\s", head)))
print("anchor w/ collections href:", len(re.findall(r'href="/collections/', head)))
print("plain text collection links outside panels:",
      len(re.findall(r'href="/collections/', head)) - sum(
          len(re.findall(r'href="/collections/', s)) for s in parts[1:]))
