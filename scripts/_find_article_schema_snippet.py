# -*- utf-8 -*-
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql
Q = """query { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 60, filenames: ["snippets/rw-article-schema.liquid"]) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
F = """query { theme(id: "gid://shopify/OnlineStoreTheme/192958988582") { files(first: 250, filenames: ["snippets/rw-article-schema.liquid","snippets/rw-blog-schema.liquid","snippets/rw-post-schema.liquid","snippets/rw-schema-article.liquid","snippets/rw-blogpost-schema.liquid"]) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
d = gql(F, {})
for n in d["theme"]["files"]["nodes"]:
    print("###", n["filename"], len(n["body"]["content"]))
    print(n["body"]["content"][:400])
