# -*- coding: utf-8 -*-
import random, time, urllib.request

for attempt in range(4):
    try:
        u = "https://reewii.com/llms.txt?cb=%d" % random.randint(100000, 999999)
        txt = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}), timeout=60).read().decode("utf-8", "ignore")
        print("len", len(txt))
        print("v1.0.0 leftover:", txt.count("v1.0.0 (2026-12-15)"))
        print("v2.2.0 cites:", txt.count("v2.2.0 (2026-12-20)"))
        print("note:", txt.count("These are the current release strings."))
        i = txt.find("These are the current release strings.")
        print(txt[i - 30:i + 700])
        break
    except Exception as e:
        print("retry", attempt + 1, type(e).__name__, str(e)[:60])
        time.sleep(12)
