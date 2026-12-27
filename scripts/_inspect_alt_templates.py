# -*- coding: utf-8 -*-
"""看 8 个非默认商品模板的 section 组成（兼容 base64 body）。"""
import base64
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
  theme(id: $id) {
    files(filenames: $names) {
      nodes {
        filename
        body {
          __typename
          ... on OnlineStoreThemeFileBodyText { content }
          ... on OnlineStoreThemeFileBodyBase64 { contentBase64 }
        }
      }
    }
  }
}
"""
TPS = ["templates/product.json", "templates/product.bedding-template.json",
       "templates/product.bedroom-furniture.json", "templates/product.clock-template.json",
       "templates/product.garden-pot-template.json", "templates/product.kid-bed-template.json",
       "templates/product.kid-room-decor-template.json", "templates/product.lighting-template.json",
       "templates/product.sofa.json"]

for f in TPS:
    n = gql(Q, {"id": THEME, "names": [f]})["theme"]["files"]["nodes"][0]
    b = n.get("body") or {}
    tn = b.get("__typename")
    c = b.get("content") or ""
    if not c and b.get("contentBase64"):
        c = base64.b64decode(b["contentBase64"]).decode("utf-8", "ignore")
    print("\n==", f, "| body:", tn, "| len:", len(c))
    m = re.search(r"\{", c)
    try:
        j = json.loads(c[m.start():] if m else c)
    except Exception as e:
        print("   parse fail:", e, "| head:", c[:120].replace("\n", " "))
        continue
    secs = j.get("sections") or {}
    order = [secs[k].get("type", "?") for k in (j.get("order") or []) if k in secs]
    print("   order:", " > ".join(order))
