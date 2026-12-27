# -*- coding: utf-8 -*-
"""读 templates/product.json 里的 faq section 结构，作为首页 FAQ 的模板。"""
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
raw = gql(Q, {"id": THEME, "names": ["templates/product.json"]})["theme"]["files"]["nodes"][0]["body"]["content"]
d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S))
for k, v in d["sections"].items():
    if v.get("type") == "faq":
        print(k, json.dumps(v, ensure_ascii=False, indent=1)[:3000])
        break
print("\norder:", d["order"])
