# -*- coding: utf-8 -*-
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0 Safari/537.36",
      "Cache-Control": "no-cache"}

def get(url):
    r = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(r, timeout=60) as resp:
        return resp.status, resp.geturl(), resp.read().decode("utf-8", "replace")

def maintext(html):
    m = re.search(r"<main[\s\S]*?</main>", html, re.I)
    seg = m.group(0) if m else html
    seg = re.sub(r"<script[\s\S]*?</script>", " ", seg, flags=re.I)
    seg = re.sub(r"<style[\s\S]*?</style>", " ", seg, flags=re.I)
    seg = re.sub(r"<[^>]+>", " ", seg)
    return re.sub(r"\s+", " ", seg).strip()

for u in ["https://reewii.com/?cb=geo2", "https://reewii.com/pages/about?cb=geo2"]:
    st, final, html = get(u)
    t = maintext(html)
    print("=", u, st, final, len(html))
    print(t[:900])
    print("...")
