# -*- coding: utf-8 -*-
import urllib.request, re
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
r = urllib.request.Request("https://reewii.com/llms.txt?cb=b2", headers=UA)
ll = urllib.request.urlopen(r, timeout=90).read().decode("utf-8", "replace")
for m in re.finditer("25243604", ll):
    print("---", m.start())
    print(ll[max(0, m.start()-220):m.start()+160].replace("\n", " | "))
