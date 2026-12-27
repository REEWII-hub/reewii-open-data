# -*- coding: utf-8 -*-
import re, json, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
      "Cache-Control": "no-cache", "Pragma": "no-cache"}

def get(url):
    r = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(r, timeout=90) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")

st, html = get("https://reewii.com/?cb=brand1")
print("HOME", st, len(html))
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
    if '"Organization"' in blk:
        txt = re.sub(r"\s+", " ", blk)
        print("ORG:", txt[:1400])
        d = json.loads(blk)
        print("PARSE OK; keys:", list(d.keys()))
        break
else:
    print("ORG NOT FOUND")

st, ll = get("https://reewii.com/llms.txt?cb=brand1")
print("LLMS", st, len(ll))
i = ll.find("What this store is")
print(ll[i:i+420])
idx = ll.find("25243604")
print("old-record-hits:", ll.count("25243604"), "| 25243603:", ll.count("25243603"))
