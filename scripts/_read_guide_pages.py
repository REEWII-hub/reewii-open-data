# -*- utf-8 -*-
import re, urllib.request, html
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0"}
for h in ["apartment-furniture-clearance-chart", "ada-vs-design-guideline-clearance", "lighting-placement"]:
    try:
        raw = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=g1" % h, headers=UA), timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        print("##", h, "ERR", e); continue
    m = re.search(r'<main[\s\S]*?</main>', raw) or re.search(r'<body[\s\S]*?</body>', raw)
    body = m.group(0) if m else raw
    body = re.sub(r"<script[\s\S]*?</script>", " ", body)
    body = re.sub(r"<style[\s\S]*?</style>", " ", body)
    body = re.sub(r"<table[\s\S]*?</table>", " [TABLE] ", body)
    txt = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", body))).strip()
    print("\n##", h, len(txt), "chars")
    print(txt[:2600])
