# -*- utf-8 -*-
"""读线上 templates/page.json，列出 section 类型，定位「Living Room Ideas / How to Furnish Your Living Room」样板来源。"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
Q = """query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
raw = gql(Q, {"id": THEME, "names": ["templates/page.json"]})["theme"]["files"]["nodes"][0]["body"]["content"]
print("page.json", len(raw), "chars")
d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S))
print("order:", d.get("order"))
for sid, sec in (d.get("sections") or {}).items():
    t = sec.get("type")
    s = sec.get("settings") or {}
    keys = {k: (str(v)[:60]) for k, v in s.items() if k in
            ("title", "heading", "text", "custom_liquid", "blog", "collection", "page", "subheading")}
    print(" -", sid, "|", t, "|", keys)
