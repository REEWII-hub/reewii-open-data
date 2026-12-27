# -*- coding: utf-8 -*-
import re, urllib.request
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
def get(u):
    r = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(r, timeout=90) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")
st, h = get("https://reewii.com/pages/about?cb=brand3")
t = re.sub(r"<script[\s\S]*?</script>", " ", h)
t = re.sub(r"<[^>]+>", " ", t); t = re.sub(r"\s+", " ", t)
i = t.find("ReeWii is a US-based")
print("ABOUT", st, "| found at", i)
print(t[i:i+260] if i > 0 else t[:400])
st, ll = get("https://reewii.com/llms.txt?cb=brand3")
j = ll.find("35438911")
print("LLMS", st, "| disambiguation at", j)
print(ll[max(0, j-260):j+200].replace("\n", " | ") if j > 0 else "NOT FOUND")
