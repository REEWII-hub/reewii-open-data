# -*- utf-8 -*-
"""拉取线上 templates/page.json 原文到 dist/theme_snapshot/。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
d = gql(Q, {"id": THEME, "names": ["templates/page.json"]})
f = d["theme"]["files"]["nodes"][0]
raw = f["body"]["content"]
os.makedirs("dist/theme_snapshot", exist_ok=True)
open("dist/theme_snapshot/templates__page.live.json", "w", encoding="utf-8").write(raw)
print("bytes", len(raw))
print("order line:", raw[:120].replace("\n", " "))
import re
m = re.search(r'"order"\s*:\s*\[(.*?)\]', raw, re.S)
print("order:", (m.group(1).strip()[:600] if m else "not found"))
