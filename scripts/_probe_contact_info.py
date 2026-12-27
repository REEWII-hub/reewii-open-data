# -*- utf-8 -*-
"""抓 /pages/contact，取真实电话与地址，用于 Organization schema。"""
import re, urllib.request

o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
h = o.open(urllib.request.Request("https://reewii.com/pages/contact?vc=3",
         headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
t = re.sub(r"<style[\s\S]*?</style>", " ", h, flags=re.I)
t = re.sub(r"<script[\s\S]*?</script>", " ", t, flags=re.I)
t = re.sub(r"<[^>]+>", " ", t)
t = re.sub(r"&nbsp;|&#39;", "'", t)
t = re.sub(r"\s+", " ", t)
for pat in [r"\+?1?\s*[\(\-]?\d{3}[\)\-\s]*\d{3}[-\s]\d{4}", r"El Monte[^.]{0,80}", r"\d{4,5}[^.]{0,60}(CA|California)", r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)[^.]{0,40}(am|pm|AM|PM)[^.]{0,40}"]:
    ms = list(re.finditer(pat, t))
    print("[%s] %d" % (pat, len(ms)))
    for m in dict.fromkeys(ms):
        print("   ", t[max(0, m.start() - 60):m.end() + 60].strip())
