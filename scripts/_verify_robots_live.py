# -*- coding: utf-8 -*-
"""线上复验 robots.txt：Bytespider / meta-externalagent 是否已放开；顺带重试 sitemap.xml。"""
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}


def get(u, t=90):
    try:
        r = OP.open(urllib.request.Request(u, headers=UA), timeout=t)
        return r.status, r.read().decode("utf-8", "ignore")
    except Exception as e:
        return getattr(e, "code", "ERR"), str(e)[:90]


st, txt = get("https://reewii.com/robots.txt?cb=geo1225")
print("robots:", st, len(txt))
for ua in ("Bytespider", "meta-externalagent"):
    m = re.search(r"User-agent:\s*%s\s*\n((?:\s*(?:Allow|Disallow):[^\n]*\n)+)" % ua, txt)
    print(" %-18s -> %s" % (ua, (m.group(1).strip().replace("\n", " | ") if m else "未找到该段")))
print(" 仍全站禁的 UA:", re.findall(r"User-agent:\s*([^\n]+)\nDisallow:\s*/\s*\n", txt))

st2, sm = get("https://reewii.com/sitemap.xml", 30)
print("\nsitemap:", st2, len(sm))
if st2 == 200:
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    print(" 子 sitemap 数:", len(locs))
    for l in locs[:12]:
        print("   ", l)
