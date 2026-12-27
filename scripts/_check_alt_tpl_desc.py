# -*- coding: utf-8 -*-
"""查 main-product / product-details 两个 section 里描述图有没有被裁的 CSS。"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILES = ["sections/main-product.liquid", "sections/product-details.liquid",
         "sections/pdp-specs.liquid", "sections/pdp-description.liquid"]
Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
nodes = gql(Q, {"id": THEME, "names": FILES})["theme"]["files"]["nodes"]
os.makedirs(os.path.join(ROOT, "theme_snapshot", "tpl"), exist_ok=True)
for n in nodes:
    c = (n.get("body") or {}).get("content") or ""
    fn = n["filename"].replace("/", "__")
    with open(os.path.join(ROOT, "theme_snapshot", "tpl", fn), "w", encoding="utf-8", newline="") as f:
        f.write(c)
    print("\n==", n["filename"], "len", len(c))
    if "description" not in c:
        print("   (no description output)")
        continue
    for m in re.finditer(r"product\.description", c):
        seg = c[max(0, m.start() - 200):m.start() + 260]
        print("   ...", " ".join(seg.split())[:420])
    for m in re.finditer(r"(object-fit:\s*cover|aspect-ratio)", c):
        print("   [crop css]", " ".join(c[max(0, m.start() - 120):m.start() + 60].split()))
