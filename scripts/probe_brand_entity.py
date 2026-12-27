# -*- coding: utf-8 -*-
import re, json, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
      "Cache-Control": "no-cache"}

def get(url):
    r = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.status, resp.read().decode("utf-8", "replace")

st, html = get("https://reewii.com/?cb=geo1")
print("HOME", st, len(html))
m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)
print("H1:", re.sub(r"<[^>]+>", " ", m.group(1)).strip()[:200] if m else "NONE")
# first paragraphs after h1
paras = re.findall(r"<p[^>]*>(.*?)</p>", html, re.S | re.I)
clean = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", p)).strip() for p in paras]
clean = [c for c in clean if len(c) > 40][:4]
for c in clean:
    print("P:", c[:220])
# organization json-ld
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
    if '"Organization"' in blk:
        print("ORG-BLOCK:", re.sub(r"\s+", " ", blk)[:900])
        break
for u in ["https://reewii.com/pages/about", "https://reewii.com/pages/about-us", "https://reewii.com/pages/contact"]:
    try:
        s, h = get(u + "?cb=geo1")
        t = re.sub(r"<[^>]+>", " ", h)
        t = re.sub(r"\s+", " ", t)
        print("PAGE", u, s, len(h), "|", t[:180])
    except Exception as e:
        print("PAGE", u, "ERR", e)
