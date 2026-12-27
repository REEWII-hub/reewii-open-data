# -*- utf-8 -*-
"""线上验收：按品类抽 PDP，检查内链块是否给了相关数据页（而不是通用 8 页）。"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($q: String!) { products(first: 2, query: $q) { nodes { handle title productType } } }
"""
TERMS = ["vanity bathroom", "crib", "fire pit", "lamp table", "rug area", "bookshelf", "desk office",
         "storage bench", "sofa sectional", "dining table set", "bar stool", "tv stand", "dresser"]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
rows = []
for term in TERMS:
    nodes = gql(Q, {"q": term})["products"]["nodes"]
    if not nodes:
        print("!! 无商品", term); continue
    p = nodes[0]
    u = "https://reewii.com/products/%s?cb=9" % p["handle"]
    try:
        html = opener.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    except Exception as e:
        print(p["handle"], "ERR", e); continue
    m = re.search(r'id="rw-sizing-title"[\s\S]{0,4000}', html)
    block = m.group(0) if m else ""
    links = re.findall(r'href="/pages/([a-z0-9\-]+)"', block)
    links = [x for x in dict.fromkeys(links) if x != "open-data"]
    rows.append({"term": term, "handle": p["handle"], "type": p["productType"], "links": links})
    print("%-18s %-44s -> %s" % (term, (p["productType"] or "-")[:44], links))
json.dump(rows, open("dist/sizing_links_verify.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n有内链块的页:", sum(1 for r in rows if r["links"]), "/", len(rows))
