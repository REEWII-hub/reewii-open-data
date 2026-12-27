# -*- coding: utf-8 -*-
import urllib.request, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept": "*/*"}

def get(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read().decode("utf-8", "ignore")

for u in ["https://reewii.com/sitemap.xml", "https://reewii.com/sitemap_pages_1.xml"]:
    try:
        s, t = get(u)
        print(u, s, len(t))
        if "sitemap_pages" in u:
            for p in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance", "sofa-sizes", "open-data"]:
                print("   ", p, t.count(p))
        else:
            print("   ", re.findall(r"<loc>([^<]+)</loc>", t))
    except Exception as e:
        print(u, "ERR", e)
