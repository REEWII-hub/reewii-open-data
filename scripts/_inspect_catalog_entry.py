# -*- coding: utf-8 -*-
"""看 catalog_json 的条目结构 + lighting-placement 正文里的可见问答。"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

cat = json.load(open(os.path.join(ROOT, "theme_snapshot", "open-data__catalog_json.json"),
                    encoding="utf-8"))
print("catalog top keys:", list(cat))
print("entries:", len(cat["dataset"]))
print("\n--- entry[0] ---")
print(json.dumps(cat["dataset"][0], ensure_ascii=False, indent=2))
print("\n--- entry[-1] ---")
print(json.dumps(cat["dataset"][-1], ensure_ascii=False, indent=2))
keys = set()
for e in cat["dataset"]:
    keys |= set(e)
print("\nunion keys:", sorted(keys))

# 正文
d = gql("query($id: ID!){ page(id:$id){ body } }", {"id": "gid://shopify/Page/173705429286"})
body = d["page"]["body"]
print("\n\n===== lighting-placement body len=%d =====" % len(body))
text = re.sub(r"<[^>]+>", " ", body)
text = re.sub(r"\s+", " ", text)
print(text[:4000])
