# -*- coding: utf-8 -*-
"""用 en-US 市场参数查 Bing 是否已收录两个新页"""
import urllib.request, urllib.parse, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9",
      "Cookie": "SRCHHPGUSR=SRCHLANG=en&BRW=W&BRH=S&CW=1280&CH=800&DPR=1&UTC=480&DM=0&HV=1&WTS=1&PRVCW=1280&PRVCH=800&SCW=1280&SCH=800"}

def fetch(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, r.read().decode("utf-8", "ignore")

qs = [
    'site:reewii.com ada-vs-design-guideline-clearance',
    'site:reewii.com apartment-furniture-clearance-chart',
    'site:reewii.com clearance chart',
]
for q in qs:
    u = ("https://www.bing.com/search?q=" + urllib.parse.quote(q) +
         "&cc=us&setlang=en-us&mkt=en-US&ensearch=1&count=20")
    try:
        s, t = fetch(u)
        blocks = re.findall(r'<li class="b_algo".*?</li>', t, re.S)
        cites = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<cite[^>]*>(.*?)</cite>", t, re.S)]
        reew = [c for c in cites if "reewii" in c.lower()]
        print("Q:", q)
        print("   status", s, "| results", len(blocks), "| reewii cites:", len(reew), reew[:4])
        print("   any cites:", [c[:70] for c in cites[:3]])
    except Exception as e:
        print("Q:", q, "ERR", e)
