# -*- utf-8 -*-
"""新建/推送主题文件（不要求线上已存在）。用法：python scripts\_push_new_theme_file.py snippets/rw-sizing-match.liquid [--apply]"""
import io, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
path = sys.argv[1]
apply_ = "--apply" in sys.argv
local = os.path.join(SNAP, path.replace("/", "__"))
new = io.open(local, encoding="utf-8", newline="").read()
print("local %d chars -> %s" % (len(new), path))

M = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename }
    userErrors { filename message }
  }
}
"""
Q = """
query($id: ID!, $names: [String!]!) { theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }
"""
if not apply_:
    print("[dry-run] 未写入。加 --apply 执行。"); sys.exit(0)
r = gql(M, {"themeId": THEME, "files": [{"filename": path, "body": {"type": "TEXT", "value": new}}]})["themeFilesUpsert"]
print("userErrors:", r["userErrors"])
back = gql(Q, {"id": THEME, "names": [path]})["theme"]["files"]["nodes"]
if back:
    same = (back[0]["body"]["content"] == new)
    print("回读 %d chars | matches local: %s" % (len(back[0]["body"]["content"]), same))
