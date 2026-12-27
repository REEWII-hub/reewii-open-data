# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}

def fetch(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, r.read().decode("utf-8", "ignore")

for q in ['site:reewii.com/pages/ada-vs-design-guideline-clearance',
          'site:reewii.com/pages/apartment-furniture-clearance-chart',
          'site:reewii.com/pages']:
    u = "https://www.bing.com/search?q=" + urllib.parse.quote(q) + "&count=30&setlang=en"
    s, t = fetch(u)
    blocks = re.findall(r'<li class="b_algo".*?</li>', t, re.S)
    cites = re.findall(r'<cite[^>]*>(.*?)</cite>', t, re.S)
    cites = [re.sub(r"<[^>]+>", "", c).strip()[:80] for c in cites]
    print("Q:", q, "| b_algo:", len(blocks), "| cites:", cites[:6])
