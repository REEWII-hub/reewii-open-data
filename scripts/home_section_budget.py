# -*- coding: utf-8 -*-
"""Per-section anchor budget on the homepage, so a cut can be decided with numbers."""
import re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
h = urllib.request.urlopen(urllib.request.Request("https://reewii.com/?cb=2", headers=UA), timeout=120).read().decode("utf-8", "replace")

parts = re.split(r'(?=<section\b)', h)
print("%-4s %-34s %-22s %7s %6s %6s" % ("#", "id", "type", "chars", "anch", "uniq"))
for i, p in enumerate(parts):
    if not p.startswith("<section"):
        continue
    head = p[:400]
    sid = (re.search(r'id="([^"]+)"', head) or [None, "-"])[1]
    stype = (re.search(r'data-section-type="([^"]*)"', head) or [None, "-"])[1]
    end = p.find("</section>")
    chunk = p if end == -1 else p[:end]
    hrefs = re.findall(r'<a\b[^>]*href="([^"]+)"', chunk)
    cols = [a for a in hrefs if a.startswith("/collections/")]
    print("%-4d %-34s %-22s %7d %6d %6d" % (i, sid[:34], stype[:22], len(chunk), len(hrefs), len(set(cols))))

# where do collection links cluster? top repeated hrefs
from collections import Counter
allc = Counter(re.findall(r'href="(/collections/[^"]+)"', h))
print("\ntop repeated collection links:")
for u, c in allc.most_common(12):
    print("  %3dx %s" % (c, u))
