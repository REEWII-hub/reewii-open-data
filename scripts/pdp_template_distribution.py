# -*- coding: utf-8 -*-
"""全站商品的模板归属分布（只取 handle + templateSuffix，轻量分页）。

用途：确认有没有商品还挂在 8 个非默认商品模板上 —— 那些模板没有 pdp-description /
pdp-scenarios 两个 section，图片裁切修复覆盖不到，需要单独核对。
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

Q = """
query($after: String) {
  products(first: 250, after: $after) {
    pageInfo { hasNextPage endCursor }
    nodes { handle templateSuffix }
  }
}
"""
by_tpl, examples, total, page = {}, {}, 0, 0
after = None
while True:
    d = gql(Q, {"after": after})["products"]
    for n in d["nodes"]:
        total += 1
        t = (n.get("templateSuffix") or "").strip() or "(default product.json)"
        by_tpl[t] = by_tpl.get(t, 0) + 1
        if t != "(default product.json)" and len(examples.get(t, [])) < 6:
            examples.setdefault(t, []).append(n["handle"])
    page += 1
    if page % 10 == 0:
        print("  ...%d pages, %d products" % (page, total), flush=True)
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

print("\ntotal products:", total)
for k, v in sorted(by_tpl.items(), key=lambda x: -x[1]):
    print("   %-34s %5d   e.g. %s" % (k, v, ", ".join(examples.get(k, [])[:2])))

p = os.path.join(ROOT, "dist", "pdp_template_distribution.json")
json.dump({"total": total, "by_template": by_tpl, "examples": examples},
          open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("report ->", p)
