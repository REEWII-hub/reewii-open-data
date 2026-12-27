# -*- coding: utf-8 -*-
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36"}

def get(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.status, r.read().decode("utf-8", "ignore")

targets = ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance"]
urls = [
    "https://reewii.com/sitemap_pages_1.xml?from=167158907174&to=173483065638",
    "https://reewii.com/sitemap_pages_2.xml",
    "https://reewii.com/sitemap_pages_1.xml?from=173483065638&to=174000000000",
]
for u in urls:
    try:
        s, t = get(u)
        print(u, s, len(t), "urls:", t.count("<loc>"))
        for tg in targets:
            print("   ", tg, t.count(tg))
    except Exception as e:
        print(u, "ERR", e)
