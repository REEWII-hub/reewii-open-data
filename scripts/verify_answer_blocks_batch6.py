# -*- coding: utf-8 -*-
"""线上验证答案块：抓集合页渲染文本，确认块首句与 DOI 都出现。"""
import io, re, sys, time, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"}
TARGETS = [
 ("bath-and-laundry-bath-vanities-and-fixtures", "A vanity needs 48 in of clear floor"),
 ("bedroom-dressers-and-nightstands", "A dresser drawer needs 21 to 23 in"),
 ("home-d-cor-wall-decor-and-signs", "Art centers at 57 in"),
 ("bath-and-laundry-laundry", "A 27 in front-load washer needs 29 in"),
 ("home-office-desk-chairs", "A desk chair needs 42 in of pull-out"),
 ("bar-stools-and-counter-stools", "A seat sits 10 to 12 in below"),
]
ok = 0
for h, head in TARGETS:
    url = "https://reewii.com/collections/%s?cb=%d" % (h, int(time.time()))
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-46s FETCH FAIL %s" % (h[:46], str(e)[:60]))
        continue
    txt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))
    a = head in txt
    b = "10.5281/zenodo.25243603" in txt
    ok += 1 if (a and b) else 0
    print("%-46s block=%-5s doi=%-5s" % (h[:46], a, b))
print("hit %d/%d" % (ok, len(TARGETS)))
