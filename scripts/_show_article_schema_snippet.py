# -*- utf-8 -*-
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
F = """query { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 1, filenames: ["snippets/rw-article-schema.liquid"]) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
d = gql(F, {})
print(d["theme"]["files"]["nodes"][0]["body"]["content"])
