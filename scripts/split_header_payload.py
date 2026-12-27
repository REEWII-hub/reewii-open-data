# -*- coding: utf-8 -*-
"""Split the header into: img tags (incl srcset), svg, inline class/style, pure markup."""
import io, re
h = io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\home_live.html",
            encoding="utf-8").read()
head = re.search(r"<header.*?</header>", h, re.S).group(0)
imgs = re.findall(r"<img[^>]*>", head, re.S)
svgs = re.findall(r"<svg.*?</svg>", head, re.S)
styles = re.findall(r"<style[^>]*>.*?</style>", head, re.S)
anchors = re.findall(r"<a\s.*?</a>", head, re.S)
print("header total   %8d" % len(head))
print("img tags       %8d  (n=%d, avg %d)" % (sum(len(x) for x in imgs), len(imgs), sum(len(x) for x in imgs) // max(1, len(imgs))))
print("svg            %8d  (n=%d)" % (sum(len(x) for x in svgs), len(svgs)))
print("style          %8d  (n=%d)" % (sum(len(x) for x in styles), len(styles)))
print("anchor tags    %8d  (n=%d)" % (sum(len(x) for x in anchors), len(anchors)))
srcset_chars = sum(len(m) for m in re.findall(r'srcset="[^"]*"', head, re.S))
print("srcset attrs   %8d  (n=%d)" % (srcset_chars, len(re.findall(r'srcset="[^"]*"', head, re.S))))
# how many distinct collection images are rendered, and how often repeated
urls = re.findall(r'collections/([a-z0-9-]+\.(?:png|jpg|jpeg|webp))', head)
from collections import Counter
c = Counter(urls)
print("collection image files:", len(urls), "unique", len(c), "| most repeated:", c.most_common(3))
# count srcset entries distribution
lens = [len(re.findall(r"\d+w", m)) for m in re.findall(r'srcset="([^"]*)"', head, re.S)]
print("srcset width entries: min %d max %d avg %.1f" % (min(lens), max(lens), sum(lens) / len(lens)))
