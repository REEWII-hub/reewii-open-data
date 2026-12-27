# -*- utf-8 -*-
"""Check whether the three calculator pages are in the pages sitemap shard."""
import re, sys, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/121.0 Safari/537.36"

idx = op.open(urllib.request.Request("https://reewii.com/sitemap.xml", headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
shards = re.findall(r"<loc>([^<]*pages[^<]*)</loc>", idx)
print("page shards:", shards)
ids = ["174306492710", "174307410214", "174308655398"]
for s in shards:
    xml = op.open(urllib.request.Request(s, headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "replace")
    locs = re.findall(r"<loc>([^<]+)</loc>", xml)
    print("%s | %d locs | ids %s" % (s.replace('https://reewii.com/', ''), len(locs), {i: any(i in l for l in locs) for i in ids}))
    for kw in ["doorway-fit-calculator", "rug-size-calculator", "sofa-size-calculator"]:
        print("   ", kw, any(kw in l for l in locs))
    time.sleep(3)
