# -*- utf-8 -*-
"""复核 7 个页面线上 meta 是否已切到新口径。"""
import re, urllib.request

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
PATHS = ["/pages/about-us", "/pages/about", "/pages/help-center", "/pages/help-center-returns",
         "/pages/faq", "/pages/refund-policy", "/pages/shipping-policy"]
OLD = re.compile(r"14-day|14 day|\$39\.99|\$8\.00|over \$100|\$100 and", re.I)
for p in PATHS:
    url = "https://reewii.com" + p + "?vc=8"
    try:
        h = opener.open(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        print(p, "ERR", e); continue
    t = re.search(r"<title>([^<]*)</title>", h)
    d = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h)
    txt = re.sub(r"<style[\s\S]*?</style>", " ", h, flags=re.I)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt)
    print("==", p)
    print("   title:", (t.group(1) if t else "")[:90])
    print("   desc :", (d.group(1) if d else "")[:170])
    for m in list(OLD.finditer(txt))[:3]:
        print("   旧值残留:", txt[max(0, m.start() - 70):m.end() + 70])
    print("   旧值命中数:", len(OLD.findall(txt)))
