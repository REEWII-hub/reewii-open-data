# -*- utf-8 -*-
"""线上复核 Organization 的 knowsAbout 与 JSON 可解析，并顺带确认首页 About 按钮已无 301。"""
import json, re, urllib.request

o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in ["https://reewii.com/?cb=41", "https://reewii.com/pages/about?cb=41"]:
    h = o.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    print("==", u.split("?")[0])
    org = None
    for m in re.finditer(r'<script type="application/ld\+json">([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1))
        except Exception as e:
            print("   JSON 解析失败:", str(e)[:70], "| 片段:", m.group(1)[:60].replace("\n", " "))
            continue
        if isinstance(d, dict) and d.get("@type") == "Organization":
            org = d
    if org:
        print("   Organization OK | knowsAbout:", org.get("knowsAbout"))
        print("   address:", (org.get("address") or {}).get("addressLocality"), "| tel:", org.get("telephone"), "| email:", org.get("email"))
    else:
        print("   未找到 Organization")
    if "/?cb" in u:
        print("   首页 about-us 链接残留:", len(re.findall(r'/pages/about-us', h)))
        print("   首页 /pages/about 链接数:", h.count('href="/pages/about"'))
