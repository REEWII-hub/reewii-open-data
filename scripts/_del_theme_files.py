# -*- utf-8 -*-
"""Delete unused theme files that cannot be root-routed (xml sitemap attempts)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

M = """mutation($id: ID!, $files: [String!]!) { themeFilesDelete(themeId: $id, files: $files) { deletedThemeFiles { filename } userErrors { field message } } }"""
d = gql(M, {"id": "gid://shopify/OnlineStoreTheme/192958988582",
            "files": ["templates/sitemap-recent.xml.liquid", "templates/rw-fresh.xml.liquid"]})
print(d)
