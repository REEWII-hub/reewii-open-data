# -*- utf-8 -*-
"""检查 pages 侧 shipping/refund/about/faq/help-center 正文里的旧配送退货数字。"""
import json, re, urllib.request

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
URLS = [
    ("page-shipping-policy", "https://reewii.com/pages/shipping-policy"),
    ("page-refund-policy", "https://reewii.com/pages/refund-policy"),
    ("page-about", "https://reewii.com/pages/about"),
    ("page-faq", "https://reewii.com/pages/faq"),
    ("help-center", "https://reewii.com/pages/help-center"),
    ("help-center-returns", "https://reewii.com/pages/help-center-returns"),
]
PATS = [r"\$\s?8(\.00)?\b", r"39\.99", r"14[-\s]day", r"14\s*days?", r"over\s*\$\s*\d+", r"minimum\s*\$?"]
out = {}
for name, u in URLS:
    try:
        h = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        out[name] = {"err": str(e)}
        print("==", name, "ERR", e)
        continue
    t = re.sub(r"<script[\s\S]*?</script>", " ", h)
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"&nbsp;", " ", t)
    t = re.sub(r"\s+", " ", t)
    rec = {"bytes": len(h), "hits": {}}
    for p in PATS:
        c = len(re.findall(p, t, re.I))
        if c:
            rec["hits"][p] = c
    out[name] = rec
    print("==", name, "bytes", len(h), "hits", rec["hits"])
    for p in PATS:
        for m in list(re.finditer(p, t, re.I))[:3]:
            print("   ", t[max(0, m.start()-70):m.end()+70].strip()[:200])
json.dump(out, open("dist/policy_body_hits.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
