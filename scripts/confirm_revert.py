# -*- coding: utf-8 -*-
"""Confirm the live header is back to the pre-change size."""
import io, re, time, urllib.request
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
req = urllib.request.Request("https://reewii.com/?cb=%d" % time.time(),
                             headers={"User-Agent": UA, "Cache-Control": "no-cache"})
h = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
head = re.search(r"<header.*?</header>", h, re.S).group(0)
print("page", len(h), "| header", len(head), "| anchors", len(re.findall(r"<a\s", head)),
      "| collections", len(re.findall(r'href="/collections/', head)),
      "| liquid errors", len(re.findall(r"Liquid error", h)))
