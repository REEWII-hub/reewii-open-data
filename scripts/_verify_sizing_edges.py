# -*- utf-8 -*-
"""复核边界品类：烤盘（不该链餐桌尺寸）、厨房岛、餐桌套装、办公椅。"""
import json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = 'query($q:String!){products(first:2,query:$q){nodes{handle title productType}}}'
for term in ["baking sheet", "kitchen island", "dining table", "office chair", "curtain panel", "area rug"]:
    nodes = gql(Q, {"q": term})["products"]["nodes"]
    if not nodes:
        print(term, "无商品"); continue
    p = nodes[0]
    o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    h = o.open(urllib.request.Request("https://reewii.com/products/%s?cb=9" % p["handle"],
               headers={"User-Agent": "Mozilla/5.0 Chrome/120"}), timeout=150).read().decode("utf-8", "replace")
    m = re.search(r'id="rw-sizing-title"[\s\S]{0,4000}', h)
    block = m.group(0) if m else ""
    links = [x for x in dict.fromkeys(re.findall(r'href="/pages/([a-z0-9\-]+)"', block)) if x != "open-data"]
    print("%-14s %-42s %-26s -> %s" % (term, p["handle"][:42], (p["productType"] or "-")[:26], links))
