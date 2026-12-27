# -*- coding: utf-8 -*-
"""看 page.style.json / page.look.json / page.tour.json 的 section 结构，判断 FAQ 插哪。"""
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
names = ["templates/page.style.json", "templates/page.look.json", "templates/page.tour.json", "templates/page.inspiration.json"]
for n in gql(Q, {"id": THEME, "names": names})["theme"]["files"]["nodes"]:
    fn = n["filename"]
    raw = (n.get("body") or {}).get("content") or ""
    try:
        d = json.loads(re.sub(r"^\s*/\*.*?\*/", "", raw, flags=re.S))
    except Exception as e:
        print(fn, "解析失败", str(e)[:60], "len", len(raw))
        continue
    print("\n== %s (%d chars) sections=%d" % (fn, len(raw), len(d.get("sections", {}))))
    for k in d.get("order") or list(d["sections"]):
        v = d["sections"].get(k) or {}
        print("   %-32s %-34s blocks=%d" % (k, v.get("type"), len(v.get("blocks") or {})))
