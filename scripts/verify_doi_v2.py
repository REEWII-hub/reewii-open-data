# -*- coding: utf-8 -*-
import re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=90).read().decode("utf-8", "ignore")

for attempt in range(6):
    t = get("https://reewii.com/llms.txt?v=%d" % int(time.time()))
    ok = "Which DOI to cite" in t and "25243604" in t and "superseded" in t
    print("llms.txt", len(t), "chars | new block:", ok)
    if ok:
        i = t.index("### Which DOI")
        print(t[i:i + 1200])
        break
    time.sleep(20)

print("=" * 60)
for u in ["https://reewii.com/pages/cite-reewii-open-data", "https://reewii.com/pages/open-data-changelog"]:
    h = get(u + "?v=%d" % int(time.time()))
    txt = re.sub(r"<[^>]+>", " ", h)
    txt = re.sub(r"\s+", " ", txt)
    print(u, "| html", len(h))
    print("  has 'Which DOI should I cite?':", "Which DOI should I cite" in txt)
    print("  'Later version DOIs':", "Later version DOIs" in txt, "| 'superseded':", "superseded" in txt)
    m = re.search(r"Which DOI should I cite\?.{0,420}", txt)
    if m:
        print("  ->", m.group(0))
    print("  html bytes", len(h))
