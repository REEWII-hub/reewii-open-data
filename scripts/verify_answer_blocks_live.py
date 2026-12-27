# -*- coding: utf-8 -*-
"""Verify the answer block renders on the live collection pages."""
import re, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
for hdl in ("sofas", "beds", "storage", "dining-room", "decor"):
    u = "https://reewii.com/collections/%s?cb=%d" % (hdl, int(time.time()))
    h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
    m = re.search(r'<section class="rw-aba".*?</section>', h, re.S)
    if not m:
        print("%-12s NO BLOCK (chars %d)" % (hdl, len(h)))
        continue
    seg = m.group(0)
    ans = re.search(r'rw-aba__a">(.*?)</p>', seg, re.S)
    nt = re.search(r'rw-aba__n">(.*?)</p>', seg, re.S)
    print("%-12s block %d chars | answer %d words | note: %s" %
          (hdl, len(seg), len((ans.group(1) if ans else "").split()),
           (nt.group(1)[:90] + "...") if nt else "none"))
    print("   ", (ans.group(1)[:120] if ans else ""))
