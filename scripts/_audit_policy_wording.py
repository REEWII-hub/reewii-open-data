# -*- utf-8 -*-
"""抓 About / 政策页 / 首页，列出配送与退货相关口径的实际表述与 meta description。"""
import json, re, urllib.request

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36",
        "Cache-Control": "no-cache"})
    return opener.open(req, timeout=150).read().decode("utf-8", "replace")

TARGETS = [
    ("about-us", "https://reewii.com/pages/about-us?vc=1"),
    ("home", "https://reewii.com/?vc=1"),
    ("shipping-policy", "https://reewii.com/policies/shipping-policy"),
    ("refund-policy", "https://reewii.com/policies/refund-policy"),
]
PATS = [
    r"free shipping[^.<]{0,80}", r"\$?\d+(\.\d\d)?\s*(minimum|threshold)?[^.<]{0,20}shipping",
    r"\d+\s*[- ]?day returns?", r"returns?[^.<]{0,40}\d+\s*days?", r"no minimum[^.<]{0,40}",
    r"on every order[^.<]{0,30}",
]
out = {}
for name, url in TARGETS:
    try:
        h = get(url)
    except Exception as e:
        out[name] = {"error": str(e)}
        continue
    meta = re.search(r'<meta[^>]+name="description"[^>]+content="([^"]*)"', h, re.I)
    og = re.search(r'<meta[^>]+property="og:description"[^>]+content="([^"]*)"', h, re.I)
    txt = re.sub(r"<script[\s\S]*?</script>", " ", h)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\s+", " ", txt)
    hits = []
    for p in PATS:
        for m in re.finditer(p, txt, re.I):
            s = txt[max(0, m.start() - 50):m.end() + 50]
            hits.append(s.strip())
    out[name] = {
        "bytes": len(h),
        "meta_desc": meta.group(1) if meta else None,
        "og_desc": og.group(1) if og else None,
        "hits": list(dict.fromkeys(hits))[:14],
    }

json.dump(out, open("dist/policy_wording_audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    print("==", k)
    if "error" in v:
        print("  ERR", v["error"]); continue
    print("  meta:", v["meta_desc"])
    for h in v["hits"]:
        print("   -", h[:160])
