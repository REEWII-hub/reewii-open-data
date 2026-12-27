# -*- coding: utf-8 -*-
"""把主题文件拉到 theme_snapshot/pdp/，并打印所有含 keyword 的行号上下文。"""
import io
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
files = sys.argv[1].split(",")
kws = sys.argv[2].split("|") if len(sys.argv) > 2 else []

for fn in files:
    node = gql(Q, {"id": THEME, "names": [fn]})["theme"]["files"]["nodes"][0]
    body = (node.get("body") or {}).get("content") or ""
    safe = fn.replace("/", "__")
    out = os.path.join(SNAP, safe)
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        f.write(body)
    print("== %s  %d chars -> %s" % (fn, len(body), safe))
    if kws:
        lines = body.split("\n")
        for i, ln in enumerate(lines):
            if any(k.lower() in ln.lower() for k in kws):
                lo, hi = max(0, i - 3), min(len(lines), i + 4)
                print("   --- L%d ---" % (i + 1))
                for j in range(lo, hi):
                    print("   %5d | %s" % (j + 1, lines[j][:300]))
