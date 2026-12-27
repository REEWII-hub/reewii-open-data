# -*- utf-8 -*-
"""验收集合页：每个集合 handle 应命中的数据页是否合理。"""
import json, re, urllib.request

HANDLES = ["sofas", "sectionals", "rug-sizes", "bathroom-vanities", "sideboards", "bar-stools",
           "nightstands", "dressers", "bookcases", "tv-stands", "dining-tables", "cribs",
           "curtains", "floor-table-lamps", "wall-art", "kitchen-islands", "office-desks", "closet-systems"]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
out = []
for h in HANDLES:
    u = "https://reewii.com/collections/%s?cb=7" % h
    try:
        html = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        print("%-22s ERR %s" % (h, e)); continue
    m = re.search(r'id="rw-sizing-title"[\s\S]{0,4000}', html)
    block = m.group(0) if m else ""
    links = [x for x in dict.fromkeys(re.findall(r'href="/pages/([a-z0-9\-]+)"', block)) if x != "open-data"]
    out.append({"handle": h, "links": links})
    print("%-22s -> %s" % (h, links))
json.dump(out, open("dist/sizing_links_collections.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
