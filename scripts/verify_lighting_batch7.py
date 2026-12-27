# -*- coding: utf-8 -*-
"""验证照明 5 个集合块 + 新数据页可访问。"""
import io, re, sys, time, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read().decode("utf-8", "replace")


t = int(time.time())
h = get("https://reewii.com/pages/lighting-placement?cb=%d" % t)
txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", h))
print("page: L01..L12 present=%s  rows=%d  quoizel-link=%s"
      % (all(("L%02d" % i) in txt for i in range(1, 13)), txt.count("published_guidance"),
         "quoizel" in txt.lower()))
for ch, head in [("lighting", "Pendants over an island hang 30 to 36 in"),
                 ("shop-lighting", "A wall sconce centres at 60 to 66 in"),
                 ("wall-lights", "Hallway sconces centre at 60 to 66 in"),
                 ("spotlights", "Recessed downlights space at half the ceiling height"),
                 ("picture-display-lighting", "An adjustable spot lights wall art")]:
    u = "https://reewii.com/collections/%s?cb=%d" % (ch, t)
    c = get(u)
    ct = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", c))
    print("%-26s block=%-5s page-link=%-5s" % (ch, head in ct, "lighting-placement" in ct))
