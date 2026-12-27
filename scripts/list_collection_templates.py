# -*- utf-8 -*-
"""列出 collection 模板文件名。"""
import sys
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql

Q = """
{ theme(id: "gid://shopify/OnlineStoreTheme/192958988582")
  { files(first: 900) { nodes { filename } } } }
"""
ns = [n["filename"] for n in gql(Q)["theme"]["files"]["nodes"]]
print([n for n in ns if n.startswith("templates/collection")])
