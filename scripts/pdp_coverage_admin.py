# -*- coding: utf-8 -*-
"""PDP 图片修复的覆盖范围：全站商品数、模板后缀分布、body_html 里带 <img> 的商品。

走 Admin API（需代理）。目的是回答"全站商品是不是都覆盖到了"：
- 主题级 CSS 只对走 pdp-description / pdp-scenarios 这两个 section 的模板生效，
  所以要把商品按 templateSuffix 分类，确认没有落在别的模板上；
- 少数商品的 body_html 里自带 <img>，那部分不经过 section 的 CSS，需要单独看。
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
    nodes { handle templateSuffix bodyHtml }
  }
}
"""
total, by_tpl, with_img, img_samples = 0, {}, [], []
after = None
while True:
    d = gql(Q, {"after": after})["products"]
    for n in d["nodes"]:
        total += 1
        t = (n.get("templateSuffix") or "").strip() or "(default product)"
        by_tpl[t] = by_tpl.get(t, 0) + 1
        bh = n.get("bodyHtml") or ""
        if "<img" in bh.lower():
            with_img.append(n["handle"])
            if len(img_samples) < 5:
                img_samples.append((n["handle"], bh[:400]))
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

print("total products:", total)
print("templateSuffix:")
for k, v in sorted(by_tpl.items(), key=lambda x: -x[1]):
    print("   %-24s %d" % (k, v))
print("products with <img> in body_html:", len(with_img))
for h in img_samples[:5]:
    print("   sample:", h[0])
out = {"total": total, "template_suffix": by_tpl, "with_img_count": len(with_img),
       "with_img_handles": with_img[:200]}
p = os.path.join(ROOT, "dist", "pdp_coverage.json")
json.dump(out, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("report ->", p)
