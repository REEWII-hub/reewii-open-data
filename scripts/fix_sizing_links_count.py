# -*- coding: utf-8 -*-
"""snippets/rw-sizing-links.liquid: 'All 7 datasets' -> 'All 25 sizing tables'。先备份再写。"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
FILE = "snippets/rw-sizing-links.liquid"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
APPLY = "--apply" in sys.argv
OLD = "All 7 datasets, with CSV and JSON"
NEW = "All 25 sizing tables, with CSV and JSON"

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
print("len:", len(c))
bak = os.path.join(SNAP, "_original__snippets__rw-sizing-links.liquid")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(c)
    print("backup ->", bak)

print("occurrences of OLD:", c.count(OLD))
for m in re.finditer(r"All \d+ (?:datasets|sizing tables)", c):
    print("  found:", m.group(0))
new = c.replace(OLD, NEW)
if new == c:
    print("nothing to change")
    sys.exit(0)
if not APPLY:
    print("[dry-run] 未写入")
    sys.exit(0)
r = gql(M, {"themeId": THEME, "files": [{"filename": FILE,
                                        "body": {"type": "TEXT", "value": new}}]})
print(r)
errs = r["themeFilesUpsert"]["userErrors"]
print("userErrors:", errs)
if not errs:
    with io.open(os.path.join(SNAP, "snippets__rw-sizing-links.liquid"), "w",
                 encoding="utf-8", newline="") as f:
        f.write(new)
    back = gql(Q, {"id": THEME, "names": [FILE]})["theme"]["files"]["nodes"][0]
    bc = (back.get("body") or {}).get("content") or ""
    print("readback ok:", NEW in bc, "| stale left:", OLD in bc)
