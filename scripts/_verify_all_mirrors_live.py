# -*- coding: utf-8 -*-
"""复核所有镜像站线上口径：旧值必须为 0，新值必须出现。"""
import re
import urllib.request

clean = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

SITES = [
    ("ghpages", "https://reewii-hub.github.io/reewii-open-data/"),
    ("netlify", "https://reewii-open-data-explorer.netlify.app/"),
    ("vercel", "https://reewii-open-data-explorer.vercel.app/"),
    ("cfpages", "https://reewii-open-data.pages.dev/"),
    ("neocities", "https://reewii-open-data.neocities.org/"),
    ("render", "https://reewii-open-data.onrender.com/"),
    ("hf-space", "https://reewii-open-data-explorer.static.hf.space/index.html"),
]

OLD = r"24 tables|275 rows|422 columns|25290889|v2\.2\.0"
print("%-11s %-6s %-6s %-6s %-6s %-8s %s" % ("site", "25t", "287r", "light", "stale", "bytes", "note"))
for name, url in SITES:
    try:
        b = clean.open(urllib.request.Request(url + "?cb=20261225", headers=UA), timeout=45).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-11s FETCH-FAIL %s" % (name, str(e)[:60]))
        continue
    f = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", b))
    old = len(re.findall(OLD, f))
    print("%-11s %-6d %-6d %-6d %-6d %-8d %s" % (
        name, len(re.findall(r"25 tables", f)), len(re.findall(r"287 rows", f)),
        f.count("Lighting"), old, len(b), "OK" if old == 0 else "STALE"))
