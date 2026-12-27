# -*- coding: utf-8 -*-
"""How much of the served HTML is pure inter-tag whitespace (a free cut)?"""
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=5", headers=UA), timeout=120).read().decode("utf-8", "replace")
i0, i1 = h.find("</head") + 7, h.find("</header") + 9


def scan(label, s):
    gaps = re.findall(r">\s{2,}<", s)
    saved = sum(len(g) - 2 for g in gaps)
    ws = sum(len(m) for m in re.findall(r"[ \t]{2,}", s))
    print("%-10s %9d chars | '>ws<' gaps %5d saving %7d (%4.1f%%) | multi-space runs %7d" %
          (label, len(s), len(gaps), saved, 100.0 * saved / len(s), ws))


scan("page", h)
scan("header", h[i0:i1])
scan("before-main", h[:h.find("<main")])

m = h.find("<main")
main_chunk = h[m:]
scan("main", main_chunk)

# any <pre>/<textarea> we must not touch?
print("\n<pre> count:", h.count("<pre"), "| <textarea>:", h.count("<textarea"), "| contenteditable:", h.count("contenteditable"))
