# -*- coding: utf-8 -*-
"""Analyse the saved homepage: H1 presence, heading structure, byte weight per section,
product card count, image count."""
import io, os, re

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
h = io.open(os.path.join(DIST, "home-live.html"), encoding="utf-8").read()
print("total bytes:", len(h))

h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", h, re.S)
print("h1 count:", len(h1), [re.sub(r"<[^>]+>", "", x).strip()[:60] for x in h1])

h2 = re.findall(r"<h2[^>]*>(.*?)</h2>", h, re.S)
print("h2 count:", len(h2))
for x in [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", y)).strip()[:60] for y in h2][:14]:
    print("   H2:", x)

print("img tags:", len(re.findall(r"<img\b", h)))
print("product card links (/products/):", len(re.findall(r'href="/products/', h)))
print("collections links:", len(re.findall(r'href="/collections/', h)))

parts = re.split(r'<section id="shopify-section-([^"]+)"', h)
print("\nper-section size (top 12):")
sizes = []
for i in range(1, len(parts) - 1, 2):
    sid = parts[i].split("__")[-1]
    sizes.append((len(parts[i + 1]), sid))
for ln, sid in sorted(sizes, reverse=True)[:12]:
    print("  %7d B  %s" % (ln, sid))
print("sections counted:", len(sizes))
