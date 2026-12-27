# -*- coding: utf-8 -*-
"""Diagnose repeated markup: product cards, nav links, section count."""
import io, re, collections

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
for tag in ("home", "coll"):
    h = io.open(r"%s\%s_live.html" % (BASE, tag), encoding="utf-8").read()
    print("=" * 60, tag, len(h))
    for pat in ("product-card", "card-wrapper", "product-item", "rw-prod", "grid__item",
                "header__menu", "mega-menu", "menu-drawer", "footer", "section-"):
        print("  %-14s %d" % (pat, h.count(pat)))
    # biggest repeated tag classes
    cls = collections.Counter(re.findall(r'class="([^"]{0,120})"', h))
    print("  top classes:")
    for c, n in cls.most_common(12):
        print("    %5d  %s" % (n, c[:100]))
    # products in listing
    prods = re.findall(r'href="/products/([a-z0-9-]+)"', h)
    print("  product links: %d unique %d" % (len(prods), len(set(prods))))
    cols = re.findall(r'href="/collections/([a-z0-9-]+)"', h)
    print("  collection links: %d unique %d" % (len(cols), len(set(cols))))
    # where does the bulk sit? split by body position
    n = len(h)
    for name, a, b in [("head", 0, n // 6), ("q2", n // 6, n // 3), ("mid", n // 3, 2 * n // 3),
                       ("late", 2 * n // 3, 5 * n // 6), ("tail", 5 * n // 6, n)]:
        seg = h[a:b]
        print("  %-5s %7d chars | svg %6d | style %6d | script %6d | img %3d | links %3d" % (
            name, b - a,
            sum(len(x) for x in re.findall(r"<svg.*?</svg>", seg, re.S)),
            sum(len(x) for x in re.findall(r"<style[^>]*>.*?</style>", seg, re.S)),
            sum(len(x) for x in re.findall(r"<script[^>]*>.*?</script>", seg, re.S)),
            seg.count("<img"), len(re.findall(r"href=\"/(?:products|collections|pages|blogs)", seg))))
