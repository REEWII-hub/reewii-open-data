# -*- coding: utf-8 -*-
"""Verify the sprite live: sizes, symbol/use integrity, no orphan paths, no liquid errors."""
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def get(u):
    req = urllib.request.Request(u + ("&" if "?" in u else "?") + "t=%d" % time.time(), headers={"User-Agent": UA})
    return urllib.request.urlopen(req, timeout=90).read().decode("utf-8", "ignore")


STAR = "M93.1162 45.5545"
CARET = "M0.75 1.625L4.5 5.375L8.25 1.625"
for url in ["https://reewii.com/collections/dressers", "https://reewii.com/"]:
    h = get(url)
    svgs = re.findall(r"<svg.*?</svg>", h, re.S)
    print("=" * 74)
    print(url, "| chars", len(h), "| liquid errors", len(re.findall("Liquid error", h)))
    print("  svg count", len(svgs), "| svg chars", sum(len(s) for s in svgs))
    print("  sprite block:", h.count('id="rw-i-star"'), "symbol(s);",
          "use rw-i-star:", len(re.findall(r'<use href="#rw-i-star"', h)))
    for name in ["rw-i-caret", "rw-i-pin", "rw-i-check", "rw-i-ruler", "rw-i-eye"]:
        s = h.count('id="%s"' % name)
        u = len(re.findall(r'<use href="#%s"' % name, h))
        if s or u:
            print("   %-14s symbol=%d use=%d" % (name, s, u))
    print("  star path occurrences (should be 1 in sprite only):", h.count(STAR))
    print("  caret path occurrences:", h.count(CARET))
