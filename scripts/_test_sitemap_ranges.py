# -*- utf-8 -*-
"""Test custom-range sitemap shards for pages and articles."""
import re, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 Chrome/121"
IDS = ["174306492710", "174307410214", "174308655398"]

def get(u):
    try:
        return op.open(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "replace")
    except Exception as e:
        return "ERR %s" % e

for u in [
    "https://reewii.com/sitemap_pages_2.xml?from=173316669735&to=999999999999",
    "https://reewii.com/sitemap_pages_1.xml?from=173705429287&to=999999999999",
]:
    x = get(u + "&cb=%d" % int(time.time()))
    if x.startswith("ERR"):
        print(u, x); continue
    locs = re.findall(r"<loc>([^<]+)</loc>", x)
    print("%-78s locs %4d | calcs %s" % (u.split("reewii.com/")[1][:60], len(locs),
                                         [i for i in IDS if any(i in l for l in locs)]))
    print("   sample:", [l.split("reewii.com/")[-1] for l in locs[:3]])
    time.sleep(4)

for u in ["https://reewii.com/sitemap_articles_1.xml?from=0&to=999999999999"]:
    x = get(u + "&cb=%d" % int(time.time()))
    if x.startswith("ERR"):
        print(u, x)
    else:
        locs = re.findall(r"<loc>([^<]+)</loc>", x)
        print("%s locs %d | will-it-fit %s" % (u, len(locs), [l for l in locs if "will-it-fit" in l]))
