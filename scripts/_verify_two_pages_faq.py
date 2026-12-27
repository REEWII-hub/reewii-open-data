# -*- utf-8 -*-
"""线上复核两页：可见 FAQ + FAQPage 数量与首问。"""
import json, re, urllib.request

o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ["https://reewii.com/pages/llms-txt?cb=31", "https://reewii.com/pages/open-data-changelog?cb=31"]:
    h = o.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    faqp = len(re.findall(r'"@type":\s*"FAQPage"', h))
    qs = len(re.findall(r'"@type":\s*"Question"', h))
    details = h.count('class="rw-faq__item"')
    first = re.search(r'"name":\s*"([^"]{10,90})",\s*"acceptedAnswer"', h)
    print(u.split("?")[0])
    print("   FAQPage", faqp, "| Question", qs, "| 可见条目", details)
    print("   首问:", first.group(1) if first else None)
    # 校验 JSON-LD 可解析
    for m in re.finditer(r'<script type="application/ld\+json">([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1))
            if d.get("@type") == "FAQPage":
                print("   JSON 解析 OK, 条目", len(d["mainEntity"]))
        except Exception as e:
            if "FAQPage" in m.group(1):
                print("   JSON 解析失败:", str(e)[:80])
