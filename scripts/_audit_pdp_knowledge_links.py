# -*- utf-8 -*-
"""抽查 PDP：页内是否链到尺寸/知识页（/pages/* 数据页、size-guide、buying guide）。"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

DATA = set("""bar-stool-height bathroom-vanity-clearance bedroom-circulation bookshelf-depth-sizes closet-aisle
closet-depth-sizes coffee-table-sizes crib-clearance curtain-rod-length desk-chair-clearance dining-chair-pullout
dining-table-sizes doorway-stair-clearance dresser-clearance furniture-clearance-dimensions kitchen-island-aisle-width
laundry-clearance lighting-placement mattress-sizes nightstand-height rug-sizes sideboard-depth sofa-sizes
tv-size-viewing-distance wall-art-hanging-height""".split())

Q = """
query { products(first: 12, sortKey: TITLE) { nodes { handle title productType tags } } }
"""
prods = gql(Q, {})["products"]["nodes"]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
rows = []
for p in prods:
    u = "https://reewii.com/products/%s?lk=2" % p["handle"]
    try:
        html = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        print(p["handle"], "ERR", e); continue
    body = html
    for tag in ["header", "footer"]:
        body = re.sub(r"<%s[\s\S]*?</%s>" % (tag, tag), " ", body, flags=re.I)
    pages = sorted(set(re.findall(r"/pages/([a-z0-9\-]+)", body)))
    know = [x for x in pages if x in DATA or x in ("size-guide", "buying-guide")]
    rows.append({"handle": p["handle"], "type": p["productType"], "pages": pages, "knowledge": know})
    print("%-46s %-18s 知识页 %d %s" % (p["handle"][:46], (p["productType"] or "-")[:18], len(know), know))
json.dump(rows, open("dist/pdp_knowledge_links.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n样本", len(rows), "| 带知识页链接的", sum(1 for r in rows if r["knowledge"]))
