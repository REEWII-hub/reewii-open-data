# -*- utf-8 -*-
"""Verify the live llms.txt after the catalog index was added."""
import io, re, time, urllib.request

op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = "Mozilla/5.0 Chrome/121"
x = op.open(urllib.request.Request("https://reewii.com/llms.txt?cb=%d" % int(time.time()),
                                   headers={"User-Agent": UA}), timeout=60).read().decode("utf-8", "replace")
print("chars", len(x), "lines", len(x.splitlines()), "links", len(re.findall(r"https://reewii", x)))
i = x.find("## Catalog index")
print(x[i:i + 700] if i > 0 else "MISSING catalog index")
