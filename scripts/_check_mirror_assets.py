# -*- coding: utf-8 -*-
import requests, re
P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0"}
hosts = [
    "https://reewii-hub.github.io/reewii-open-data",
    "https://reewii-open-data-explorer.netlify.app",
    "https://reewii-reewii-open-data-explorer.static.hf.space",
    "https://reewii-open-data.onrender.com",
    "https://reewii-open-data.pages.dev",
    "https://reewii-open-data.neocities.org",
    "https://reewii-open-data-explorer.vercel.app",
]
for h in hosts:
    try:
        s = requests.get(h + "/sitemap.xml", headers=UA, proxies=P, timeout=40)
        d = requests.get(h + "/data/mattress-sizes.csv", headers=UA, proxies=P, timeout=40)
        locs = len(re.findall(r"<loc>", s.text)) if s.status_code == 200 else -1
        print(h.split("//")[1][:42], "| sitemap", s.status_code, "locs", locs, "| data", d.status_code)
    except Exception as e:
        print(h, "ERR", str(e)[:70])
