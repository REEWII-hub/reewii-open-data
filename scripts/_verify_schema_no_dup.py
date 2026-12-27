# -*- utf-8 -*-
"""抽查各模板代表页：WebPage 族节点数量（应为 1）、FAQPage=1、JSON 可解析、H1=1。"""
import gzip, json, re, urllib.request

URLS = ["/pages/sofa-sizes", "/pages/style-boho", "/pages/look-lr-modern-organic",
        "/pages/room-tour-daniels-calm-austin-bedroom", "/pages/help-center",
        "/pages/reviews", "/pages/small-spaces", "/pages/shop-by-style",
        "/pages/shop-by-need", "/pages/inspiration-living-room", "/pages/faq",
        "/pages/contact", "/pages/about", "/pages/size-guide", "/pages/open-data",
        "/pages/lighting-placement", "/pages/seasonal", "/pages/buying-guide"]
FAM = {"WebPage", "ContactPage", "AboutPage", "TechArticle", "Article", "CollectionPage"}
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Accept-Encoding": "gzip"}
o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
for u in URLS:
    r = o.open(urllib.request.Request("https://reewii.com" + u + "?cb=81", headers=UA), timeout=180)
    b = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        b = gzip.decompress(b)
    h = b.decode("utf-8", "replace")
    fam, faq, bad, ids = [], 0, 0, []
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            bad += 1
            continue
        if isinstance(d, dict):
            t = d.get("@type")
            if t in FAM:
                fam.append((t, d.get("@id")))
            if t == "FAQPage":
                faq += 1
            if d.get("@id"):
                ids.append(d["@id"])
    dup = len(ids) - len(set(ids))
    h1 = len(re.findall(r"<h1[ >]", h))
    flag = "OK" if (len(fam) == 1 and faq == 1 and bad == 0 and dup == 0 and h1 == 1) else "CHECK"
    print("%-42s %-6s fam=%s faq=%d bad=%d dupId=%d h1=%d" % (u, flag, fam, faq, bad, dup, h1))
