# -*- coding: utf-8 -*-
"""核实 FAQ 里要引用的链接是否 200：各风格集合、房间集合、尺寸/数据页。"""
import urllib.request

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0", "Cache-Control": "no-cache"}
URLS = []
for s in ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial", "minimalist",
          "farmhouse", "contemporary", "scandinavian", "french-country", "shabby-chic", "mid-century-modern"]:
    URLS.append("https://reewii.com/collections/" + s)
URLS += ["https://reewii.com/collections/living-room", "https://reewii.com/collections/bedroom",
         "https://reewii.com/collections/dining-and-kitchen", "https://reewii.com/collections/outdoor",
         "https://reewii.com/collections/home-office",
         "https://reewii.com/pages/open-data", "https://reewii.com/pages/size-guide",
         "https://reewii.com/pages/rug-sizes", "https://reewii.com/pages/sofa-sizes",
         "https://reewii.com/pages/dining-table-sizes", "https://reewii.com/pages/bedroom-circulation",
         "https://reewii.com/pages/lighting-placement", "https://reewii.com/pages/mattress-sizes"]


def probe(u):
    try:
        r = OP.open(urllib.request.Request(u, headers=UA), timeout=45)
        code = r.status
        body = r.read(2000).decode("utf-8", "ignore")
        empty = "No products found" in body or "no products" in body.lower()
        return code, "empty" if empty else "ok"
    except Exception as e:
        return getattr(e, "code", "ERR"), str(e)[:40]


for u in URLS:
    c, note = probe(u)
    print("%-58s %s %s" % (u.replace("https://reewii.com", ""), c, note))
