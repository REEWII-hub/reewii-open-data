# -*- utf-8 -*-
"""查首页模板 JSON 里的 /pages/about-us 引用，并列出后台 URL 重定向里 about 相关记录。"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

Q = """
query($names: [String!]!) {
  theme(id: "gid://shopify/OnlineStoreTheme/192958988582") {
    files(filenames: $names, first: 1) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } }
  }
}
"""
for name in ["templates/index.json", "sections/footer.liquid", "snippets/rw-footer.liquid"]:
    nodes = gql(Q, {"names": [name]})["theme"]["files"]["nodes"]
    if not nodes:
        print(name, "不存在"); continue
    c = nodes[0]["body"]["content"]
    hits = [m.start() for m in re.finditer(r"/pages/about-us", c)]
    print(name, "| 长度", len(c), "| about-us 命中", len(hits))
    for i in hits[:5]:
        print("    ...", c[max(0, i - 120):i + 40].replace("\n", " "))

R = """
query { urlRedirects(first: 20, query: "path:/pages/about") { nodes { id path target } } }
"""
try:
    d = gql(R, {})
    print("\nURL 重定向:", json.dumps(d["urlRedirects"]["nodes"], ensure_ascii=False))
except Exception as e:
    print("\nurlRedirects 查询失败:", str(e)[:200])
