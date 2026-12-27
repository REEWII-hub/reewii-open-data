# -*- utf-8 -*-
import re, sys, urllib.request, html
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0"}
for h in ["refund-policy", "shipping-policy", "bulk-order", "free-interior-design-service",
          "log-in-to-view-price", "about-us", "data-sharing-opt-out"]:
    try:
        raw = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=t" % h, headers=UA), timeout=90)
        raw = raw.read().decode("utf-8", "ignore")
    except Exception as e:
        print("##", h, "ERR", e)
        continue
    m = re.search(r'<main[\s\S]*?</main>', raw) or re.search(r'<body[\s\S]*?</body>', raw)
    body = m.group(0) if m else raw
    body = re.sub(r"<script[\s\S]*?</script>", " ", body)
    body = re.sub(r"<style[\s\S]*?</style>", " ", body)
    txt = html.unescape(re.sub(r"<[^>]+>", " ", body))
    txt = re.sub(r"\s+", " ", txt).strip()
    print("\n##", h, len(txt), "chars")
    print(txt[:2200])
