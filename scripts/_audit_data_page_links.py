# -*- utf-8 -*-
"""统计 25 个数据页 / 关键知识页里指向商品集合、商品、指南的链接数量。"""
import json, re, urllib.request

PAGES = """bar-stool-height bathroom-vanity-clearance bedroom-circulation bookshelf-depth-sizes closet-aisle
closet-depth-sizes coffee-table-sizes crib-clearance curtain-rod-length desk-chair-clearance dining-chair-pullout
dining-table-sizes doorway-stair-clearance dresser-clearance furniture-clearance-dimensions kitchen-island-aisle-width
laundry-clearance lighting-placement mattress-sizes nightstand-height rug-sizes sideboard-depth sofa-sizes
tv-size-viewing-distance wall-art-hanging-height""".split()
EXTRA = ["size-guide", "open-data", "cite-reewii-open-data"]

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
rows = []
for h in PAGES + EXTRA:
    u = "https://reewii.com/pages/%s?lk=1" % h
    try:
        html = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        rows.append({"handle": h, "error": str(e)}); print(h, "ERR", e); continue
    # 只取正文区域（去掉头部导航/底部）
    body = html
    for tag in ["header", "footer"]:
        body = re.sub(r"<%s[\s\S]*?</%s>" % (tag, tag), " ", body, flags=re.I)
    cols = sorted(set(re.findall(r"/collections/([a-z0-9\-]+)", body)))
    prods = sorted(set(re.findall(r"/products/([a-z0-9\-]+)", body)))
    blogs = sorted(set(re.findall(r"/blogs/[a-z0-9\-]+/[a-z0-9\-]+", body)))
    guides = sorted(set(re.findall(r"/pages/([a-z0-9\-]+)", body)))
    guides = [g for g in guides if g not in PAGES and g != h][:8]
    rows.append({"handle": h, "collections": cols, "products": len(prods), "blogs": len(blogs), "pages": guides})
    print("%-38s 集合 %2d | 商品 %2d | 博客 %2d | 其他页 %2d  %s" % (h, len(cols), len(prods), len(blogs), len(guides), ",".join(cols[:6])))

json.dump(rows, open("dist/data_pages_link_audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
zero = [r["handle"] for r in rows if not r.get("error") and not r.get("collections") and not r.get("products")]
print("\n无任何商品/集合链接的页面:", len(zero), zero)
