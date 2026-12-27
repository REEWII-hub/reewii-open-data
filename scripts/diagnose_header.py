# -*- coding: utf-8 -*-
"""Where exactly is the bulk: header vs main vs footer; and is the menu duplicated?"""
import io, re, collections
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"

for tag in ("home", "coll"):
    h = io.open(r"%s\%s_live.html" % (BASE, tag), encoding="utf-8").read()
    print("=" * 60, tag, len(h))
    for name, pat in [("header", r"<header.*?</header>"),
                      ("nav-block", r'<div class="mega-menu.*?(?=<div class="mega-menu|</header)'),
                      ("footer", r"<footer.*?</footer>")]:
        ms = re.findall(pat, h, re.S)
        print("  %-10s blocks %3d chars %8d" % (name, len(ms), sum(len(m) for m in ms)))
    # how many times a single collection link repeats
    for hd in ("dressers", "bathroom-storage", "fall-decor"):
        n = len(re.findall(r'href="[^"]*/collections/%s"' % hd, h))
        print("  /collections/%s appears %d times" % (hd, n))
    # mega-menu nesting depth probe
    i = h.find("mega-menu")
    print("  first mega-menu context:", h[max(0, i - 200):i + 300].replace("\n", " ")[:400])
    # anchors inside header
    m = re.search(r"<header.*?</header>", h, re.S)
    if m:
        seg = m.group(0)
        print("  header: links %d, svg chars %d, style chars %d" % (
            len(re.findall(r"<a\s", seg)),
            sum(len(x) for x in re.findall(r"<svg.*?</svg>", seg, re.S)),
            sum(len(x) for x in re.findall(r"<style[^>]*>.*?</style>", seg, re.S))))
