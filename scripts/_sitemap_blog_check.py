# -*- utf-8 -*-
"""Check the blogs sitemap shard for the new article."""
import re, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh) Chrome/121.0 Safari/537.36"
idx = op.open(urllib.request.Request("https://reewii.com/sitemap.xml?cb=%d" % int(time.time()), headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
shards = re.findall(r"<loc>([^<]*blog[^<]*)</loc>", idx)
print("blog shards:", shards)
for s in shards:
    s = s.replace("&amp;", "&")
    xml = op.open(urllib.request.Request(s, headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "replace")
    locs = re.findall(r"<loc>([^<]+)</loc>", xml)
    hit = [l for l in locs if "will-it-fit" in l]
    print(s, "| locs", len(locs), "| will-it-fit:", hit)
    time.sleep(2)
