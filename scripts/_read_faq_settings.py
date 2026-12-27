# -*- coding: utf-8 -*-
"""打印 product.json 里 faq_main 的 section settings，以及 schema_faq section 的 type 与内容。"""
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
faq = d["sections"]["faq_main"]
print("faq_main settings:")
print(json.dumps(faq.get("settings"), ensure_ascii=False, indent=1))
print("\nblocks 数:", len(faq.get("blocks", {})), "| 问题列表:")
for k, b in faq["blocks"].items():
    print("  ", k, "|", b["settings"].get("heading"))
sf = d["sections"].get("schema_faq")
print("\nschema_faq section:", json.dumps(sf, ensure_ascii=False)[:1200] if sf else "无")
