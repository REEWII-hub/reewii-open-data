# -*- coding: utf-8 -*-
"""Is /llms.txt actually a redirect to /agents.md? And what does each start with?"""
import re, urllib.request, time
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/131.0.0.0 Safari/537.36")
for u in ["https://reewii.com/llms.txt", "https://reewii.com/agents.md"]:
    req = urllib.request.Request(u + "?cb=%d" % time.time(), headers={"User-Agent": UA})
    r = urllib.request.urlopen(req, timeout=60)
    body = r.read().decode("utf-8", "ignore")
    print("=" * 70)
    print("url:", u)
    print("final:", r.geturl(), "| chars:", len(body), "| ctype:", r.headers.get("content-type"))
    print("head:", re.sub(r"\s+", " ", body[:300]))
