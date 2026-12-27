# -*- utf-8 -*-
"""读 snippets/rw-collection-faq.liquid 与 rw-collection-schema.liquid，看集合页 FAQ 的生成逻辑。"""
import sys

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

NAMES = ["snippets/rw-collection-faq.liquid", "snippets/rw-collection-schema.liquid",
         "snippets/rw-answer-block.liquid"]
Q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
for n in gql(Q, {"id": "gid://shopify/OnlineStoreTheme/192958988582", "f": NAMES})["theme"]["files"]["nodes"]:
    c = n["body"]["content"]
    print("\n===== %s (%d chars) =====" % (n["filename"], len(c)))
    print(c)
