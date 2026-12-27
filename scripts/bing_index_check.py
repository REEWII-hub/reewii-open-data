# -*- coding: utf-8 -*-
import urllib.request, urllib.parse, re

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}

def fetch(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return r.status, r.read().decode("utf-8", "ignore")

for q in ['site:reewii.com/pages/ada-vs-design-guideline-clearance',
          'site:reewii.com apartment furniture clearance chart']:
    u = "https://www.bing.com/search?q=" + urllib.parse.quote(q) + "&count=20&setlang=en"
    try:
        s, t = fetch(u)
        hits = len(re.findall(r"reewii\.com", t))
        has_ada = t.count("ada-vs-design-guideline-clearance")
        print("Q:", q, "|", s, "| reewii mentions:", hits, "| target url mentions:", has_ada,
              "| 'no results':", "没有与此相关的结果" in t or "There are no results" in t)
    except Exception as e:
        print("Q:", q, "ERR", e)
