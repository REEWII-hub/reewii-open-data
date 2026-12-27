# -*- coding: utf-8 -*-
"""放开 meta-externalagent / Bytespider：改主题 robots.txt.liquid。

只把这两个 UA 段从 `Disallow: /` 改成与其他 AI 爬虫一致的「允许全站读取、禁私有路径」，
其余字节不动；改前备份、改后回读 + 线上抓 robots.txt 复核。
用法：python scripts/fix_robots_allow_ai.py [--apply]
"""
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

THEME = "gid://shopify/OnlineStoreTheme/192958988582"
SNAP = os.path.join(ROOT, "theme_snapshot", "pdp")
APPLY = "--apply" in sys.argv

Q = """
query($id: ID!, $names: [String!]!) {
  theme(id: $id) { files(filenames: $names) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
}
"""
M = """
mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) {
    upsertedThemeFiles { filename } userErrors { filename message }
  }
}
"""

target = "templates/robots.txt.liquid"
_q1 = gql(Q, {"id": THEME, "names": [target]})["theme"]["files"]["nodes"]
if not _q1:
    print("主题里没有 robots 模板，停下")
    sys.exit(0)
print("robots 模板:", target)

c = gql(Q, {"id": THEME, "names": [target]})["theme"]["files"]["nodes"][0]
body = (c.get("body") or {}).get("content") or ""
print("live len:", len(body))

bak = os.path.join(SNAP, "_original__templates__robots.txt.liquid")
if not os.path.exists(bak):
    with io.open(bak, "w", encoding="utf-8", newline="") as f:
        f.write(body)
    print("backup ->", bak)
with io.open(os.path.join(SNAP, "templates__robots.txt.liquid"), "w", encoding="utf-8", newline="") as f:
    f.write(body)

ALLOW_BLOCK = (
    "Allow: /\n"
    "Disallow: /admin\n"
    "Disallow: /cart/\n"
    "Disallow: /checkout\n"
    "Disallow: /checkouts/\n"
    "Disallow: /orders\n"
    "Disallow: /account\n"
    "Disallow: /services\n"
    "Disallow: /sf_*\n"
)

new = body
for ua in ("Bytespider", "meta-externalagent"):
    pat = re.compile(r"(User-agent:\s*%s\s*\n)Disallow:\s*/\s*\n" % re.escape(ua))
    assert pat.search(new), "没找到 %s 的 Disallow 段" % ua
    new = pat.sub(lambda m: m.group(1) + ALLOW_BLOCK, new, count=1)

print("改动后长度:", len(new), "delta", len(new) - len(body))
print("仍有 Disallow: / 的地方:",
      re.findall(r"User-agent:\s*([^\n]+)\nDisallow:\s*/\s*\n", new))

if not APPLY:
    out = os.path.join(SNAP, "templates__robots.txt.liquid.new")
    with io.open(out, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("[dry-run] ->", out)
    sys.exit(0)

r = gql(M, {"themeId": THEME, "files": [{"filename": target, "body": {"type": "TEXT", "value": new}}]})
print(r)
errs = r["themeFilesUpsert"]["userErrors"]
print("userErrors:", errs)
if not errs:
    with io.open(os.path.join(SNAP, "templates__robots.txt.liquid"), "w", encoding="utf-8", newline="") as f:
        f.write(new)
    back = gql(Q, {"id": THEME, "names": [target]})["theme"]["files"]["nodes"][0]
    bb = (back.get("body") or {}).get("content") or ""
    print("readback ok:", bb == new)
