# -*- coding: utf-8 -*-
import urllib.request, re, random

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

def get(u):
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.status, r.read().decode("utf-8", "ignore")

for slug in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance"]:
    u = "https://reewii.com/pages/%s?cb=%d" % (slug, random.randint(1000, 9999))
    s, t = get(u)
    robots = re.findall(r'<meta[^>]+name="robots"[^>]*>', t)
    canon = re.findall(r'<link[^>]+rel="canonical"[^>]*>', t)
    title = re.findall(r"<title>(.*?)</title>", t, re.S)
    h1 = re.findall(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    print(u.split("?")[0], s, len(t))
    print("   robots:", robots[:1])
    print("   canonical:", canon[:1])
    print("   title:", (title[0].strip()[:90] if title else None))
    print("   h1:", (re.sub(r"<[^>]+>", "", h1[0]).strip()[:70] if h1 else None))
    print("   in sitemap hint: pages listed count in page:", t.count("sitemap"))
