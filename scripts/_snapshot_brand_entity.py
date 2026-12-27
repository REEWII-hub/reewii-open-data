# -*- coding: utf-8 -*-
"""抓当前站内品牌实体四处改造的实际文本，作为 47 复测的期望值。"""
import re, urllib.request

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=45).read().decode("utf-8", "ignore")

home = get("https://reewii.com/")
org = re.search(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', home, re.S)
for b in blocks:
    if '"Organization"' in b:
        print("=== Organization JSON-LD ===")
        print(b.strip()[:1800])
        break

about = get("https://reewii.com/pages/about")
m = re.search(r'<meta name="description" content="([^"]*)"', about)
print("\n=== /pages/about meta ===")
print(m.group(1) if m else "n/a")
txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", about, flags=re.S)
txt = re.sub(r"<[^>]+>", " ", txt)
txt = re.sub(r"\s+", " ", txt)
i = txt.find("ReeWii is")
print(txt[i:i + 420] if i >= 0 else txt[:420])

llms = get("https://reewii.com/llms.txt")
print("\n=== llms.txt head ===")
print("\n".join(llms.splitlines()[:24]))
