# -*- coding: utf-8 -*-
"""给 rw-style-faq 加一个门禁：page.custom.faq_schema_only = true 时不出可见块（交给 rw-faq-schema-only 只出 schema）。
避免 apartment / ada 两页正文已有可见问答时被重复渲染一遍。
"""
import io, json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNIPPET = "snippets/rw-style-faq.liquid"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")

Q = """query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
M = """mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) { themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } userErrors { filename message } } }"""

apply_ = "--apply" in sys.argv
live = gql(Q, {"id": THEME, "names": [SNIPPET]})["theme"]["files"]["nodes"][0]
raw = (live.get("body") or {}).get("content") or ""
bak = os.path.join(SNAP, "_original__snippets__rw-style-faq.liquid")
if not os.path.exists(bak):
    io.open(bak, "w", encoding="utf-8", newline="").write(raw)
    print("backup ->", bak, len(raw))

OLD = "{%- if rw_faq != blank and rw_faq.size > 0 -%}"
NEW = "{%- assign rw_only = page.metafields.custom.faq_schema_only.value -%}\n{%- if rw_faq != blank and rw_faq.size > 0 and rw_only != true -%}"
if NEW in raw:
    print("已加门禁，无改动"); sys.exit(0)
if OLD not in raw:
    print("找不到目标行，未改动"); sys.exit(1)
new = raw.replace(OLD, NEW, 1)
print("live %d -> new %d chars" % (len(raw), len(new)))
if not apply_:
    print("[dry-run] 加 --apply 写入"); sys.exit(0)
r = gql(M, {"themeId": THEME, "files": [{"filename": SNIPPET, "body": {"type": "TEXT", "value": new}}]})
print("userErrors:", r["themeFilesUpsert"]["userErrors"])
