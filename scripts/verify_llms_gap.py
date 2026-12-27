# -*- coding: utf-8 -*-
import random, time, urllib.request

for attempt in range(4):
    try:
        u = "https://reewii.com/llms.txt?cb=%d" % random.randint(100000, 999999)
        rq = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"})
        txt = urllib.request.urlopen(rq, timeout=60).read().decode("utf-8", "ignore")
        print("len", len(txt), "attempt", attempt + 1)
        for m in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance",
                  "What furniture fits in a studio", "ADA clearance vs design guideline"]:
            print("  ", txt.count(m), m)
        i = txt.find("What furniture fits")
        print(txt[i - 60:i + 520] if i > 0 else "NOT FOUND")
        break
    except Exception as e:
        print("retry", attempt + 1, type(e).__name__, str(e)[:80])
        time.sleep(12)
