# -*- coding: utf-8 -*-
import random, re, urllib.request

HANDLES = ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance"]
MARKERS = ["rw-d-tbl", "Catalogue release v2.3.0", "10.5281/zenodo.25243603", "rw-d-faq",
           "apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance"]

for h in HANDLES:
    u = "https://reewii.com/pages/%s?cb=%d" % (h, random.randint(100000, 999999))
    rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
    html = urllib.request.urlopen(rq, timeout=60).read().decode("utf-8", "ignore")
    print("==", h, "len", len(html))
    for m in MARKERS + ["124", "132", "36 in", "24 in"]:
        print("   ", m, html.count(m))
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    print("   title:", (t.group(1).strip()[:110] if t else None))
    for pat in [r'name="description" content="(.*?)"', r'property="og:description" content="(.*?)"']:
        d = re.search(pat, html, re.S)
        print("   ", pat.split('"')[0], ":", (d.group(1)[:110] if d else None))
    # 正文可见词数
    body = html[html.find('<div class="rw-d"'):] if '<div class="rw-d"' in html else html
    body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", body, flags=re.S)
    txt = re.sub(r"<[^>]+>", " ", body)
    print("    body words:", len(txt.split()))
