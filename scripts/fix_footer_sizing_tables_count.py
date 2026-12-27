# -*- coding: utf-8 -*-
"""页脚 'All 24 sizing tables' -> 25。先备份原件再写回。"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILE = "layout/theme.liquid"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
APPLY = "--apply" in sys.argv

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) {
    files(filenames: $names) {
      nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } }
    }
  }
}
"""
M = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename } userErrors { filename message }
  }
}
"""
cur = gql(Q, {"id": THEME, "names": [FILE]})["theme"]["files"]["nodes"][0]
c = (cur.get("body") or {}).get("content") or ""
bak = os.path.join(SNAP, "_original__layout__theme.liquid")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(c)
    print("backup ->", bak)

new = c.replace("All 24 sizing tables", "All 25 sizing tables")
print("replacements:", c.count("All 24 sizing tables"))
for m in re.finditer(r"All \d+ sizing tables", c):
    print("  found:", m.group(0))
if new == c:
    print("nothing to change")
    sys.exit(0)
if not APPLY:
    print("[dry-run] 未写入")
    sys.exit(0)
r = gql(M, {"themeId": THEME, "files": [{"filename": FILE,
                                        "body": {"type": "TEXT", "value": new}}]})
print(r)
with io.open(os.path.join(SNAP, "layout__theme.liquid"), "w", encoding="utf-8", newline="") as f:
    f.write(new)
