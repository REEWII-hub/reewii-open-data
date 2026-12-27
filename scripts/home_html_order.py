# -*- coding: utf-8 -*-
"""Where in the HTML the homepage's weight actually sits: head -> nav -> main."""
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=3", headers=UA), timeout=120).read().decode("utf-8", "replace")
n = len(h)
print("total chars:", n)

def stat(label, chunk):
    a = len(re.findall(r"<a\b", chunk))
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", chunk, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    w = len([x for x in re.split(r"\s+", t) if x])
    print("  %-22s %9d chars (%5.1f%%) %5d anchors %6d words" % (label, len(chunk), 100.0 * len(chunk) / n, a, w))

i_main = h.find("<main")
i_head_end = h.find("</head>")
i_header_end = h.find("</header>")
i_first_section = h.find("<section")

stat("head", h[:i_head_end + 7] if i_head_end > 0 else "")
stat("header(nav)", h[i_head_end + 7:i_header_end + 9] if i_header_end > 0 else "(none)")
stat("before <main>", h[:i_main] if i_main > 0 else "")
stat("main", h[i_main:] if i_main > 0 else "")
print("\nindex of <main>:", i_main, "of", n, "= %.1f%% into the file" % (100.0 * i_main / n))
print("index of </header>:", i_header_end, "= %.1f%%" % (100.0 * i_header_end / n))
print("first <section> at:", i_first_section, "= %.1f%%" % (100.0 * i_first_section / n))

# how much of the doc is JSON/JS payload that a text extractor will skip anyway
for pat, name in ((r"<script[^>]*>", "script tags"), (r"application/ld\+json", "ld+json"), (r"<svg", "inline svg")):
    print("  %-14s %d" % (name, len(re.findall(pat, h))))
