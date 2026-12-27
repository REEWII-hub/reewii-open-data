# -*- utf-8 -*-
"""拉线上指定主题文件到 theme_snapshot/pdp/<文件名 __ 化>，供 _push_theme_file.py 使用。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($filenames: [String!]!) {
  theme(id: "gid://shopify/OnlineStoreTheme/192958988582") {
    files(filenames: $filenames, first: 1) { nodes { filename size body { ... on OnlineStoreThemeFileBodyText { content } } } }
  }
}
"""
names = sys.argv[1:]
d = gql(Q, {"filenames": names})["theme"]["files"]["nodes"]
for n in d:
    dest = os.path.join("theme_snapshot", "pdp", n["filename"].replace("/", "__"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="") as f:
        f.write(n["body"]["content"])
    print("saved", dest, len(n["body"]["content"]))
