# -*- coding: utf-8 -*-
"""把改好的 pdp-description.liquid 推回主题（先备份线上原件）。

用法：
  python scripts/_push_theme_file.py sections/pdp-description.liquid          # dry-run
  python scripts/_push_theme_file.py sections/pdp-description.liquid --apply
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")

path = sys.argv[1]
apply_ = "--apply" in sys.argv
local = os.path.join(SNAP, path.replace("/", "__"))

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
    upsertedThemeFiles { filename }
    userErrors { filename message }
  }
}
"""

cur = gql(Q, {"id": THEME, "names": [path]})["theme"]["files"]["nodes"][0]
orig = (cur.get("body") or {}).get("content") or ""
bak = os.path.join(SNAP, "_original__" + path.replace("/", "__"))
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(orig)
    print("backup ->", bak, len(orig), "chars")

new = io.open(local, encoding="utf-8", newline="").read()
print("live %d chars | local %d chars | delta %+d" % (len(orig), len(new), len(new) - len(orig)))

if "object-fit: cover" in new:
    print("!! 本地文件里仍有 object-fit: cover")

if not apply_:
    print("\n[dry-run] 未写入。加 --apply 执行。")
    sys.exit(0)

r = gql(M, {"themeId": THEME,
            "files": [{"filename": path, "body": {"type": "TEXT", "value": new}}]})
print(json.dumps(r, ensure_ascii=False))

chk = gql(Q, {"id": THEME, "names": [path]})["theme"]["files"]["nodes"][0]
live = (chk.get("body") or {}).get("content") or ""
print("live now %d chars; matches local: %s" % (len(live), live == new))
