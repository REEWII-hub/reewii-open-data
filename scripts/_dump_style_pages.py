# -*- coding: utf-8 -*-
"""抓 14 个 style 页的正文骨架（标题 + 各级小标题 + 段落前 160 字），用于编写有依据的 FAQ。"""
import json
import re
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
STYLES = ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial", "minimalist",
          "farmhouse", "contemporary", "scandinavian", "french-country", "shabby-chic", "mid-century-modern"]


def clean(h):
    h = re.sub(r"(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?s)<[^>]+>", "\n", h)
    h = re.sub(r"&nbsp;", " ", h)
    h = re.sub(r"&amp;", "&", h)
    h = re.sub(r"[ \t]+", " ", h)
    lines = [l.strip() for l in h.split("\n")]
    return [l for l in lines if l]


out = {}
for s in STYLES:
    u = "https://reewii.com/pages/style-%s?cb=1" % s
    try:
        html = OP.open(urllib.request.Request(u, headers=UA), timeout=90).read().decode("utf-8", "ignore")
    except Exception as e:
        print(s, "ERR", str(e)[:50])
        continue
    main = re.search(r'(?s)<main.*?</main>', html)
    body = main.group(0) if main else html
    body = re.sub(r'(?s)<nav.*?</nav>', ' ', body)
    lines = clean(body)
    h2 = re.findall(r"(?s)<h2[^>]*>(.*?)</h2>", body)
    h3 = re.findall(r"(?s)<h3[^>]*>(.*?)</h3>", body)
    out[s] = {"h2": [clean(x)[0] if clean(x) else "" for x in h2][:12],
              "h3": [clean(x)[0] if clean(x) else "" for x in h3][:14],
              "paras": [l for l in lines if len(l) > 80][:6]}
    print("\n===", s, "| h2:", len(h2), "h3:", len(h3))
    print("  H2:", " / ".join(out[s]["h2"][:8]))
    print("  H3:", " / ".join(out[s]["h3"][:10]))
    for p in out[s]["paras"][:3]:
        print("  P:", p[:200])

json.dump(out, open("dist/style_pages_text.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n-> dist/style_pages_text.json")
