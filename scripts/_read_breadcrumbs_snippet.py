# -*- coding: utf-8 -*-
"""读 sections/rw-breadcrumbs.liquid + 三个类目页模板（contact / seasonal / b2b-registration）。"""
import io, json, sys, urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

NAMES = ["sections/rw-breadcrumbs.liquid", "templates/page.contact.json",
         "templates/page.seasonal.json", "templates/page.b2b-registration.json"]
Q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
r = gql(Q, {"id": "gid://shopify/OnlineStoreTheme/192958988582", "f": NAMES})["theme"]["files"]["nodes"]
for n in r:
    c = n["body"]["content"]
    print("\n===== %s (%d chars) =====" % (n["filename"], len(c)))
    print(c[:3000] if not n["filename"].startswith("sections/") else c)
