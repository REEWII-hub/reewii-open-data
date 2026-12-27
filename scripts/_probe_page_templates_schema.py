# -*- utf-8 -*-
"""按页面模板分组，列出每个模板文件是否已挂 rw-page-webpage-schema。"""
import io, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

rows = json.load(io.open("dist/pages_templates.json", encoding="utf-8"))
suf = {}
for r in rows:
    s = r.get("templateSuffix") or "(none)"
    suf.setdefault(s, []).append(r.get("handle"))
print("模板后缀 -> 页面数：")
for k, v in sorted(suf.items(), key=lambda x: -len(x[1])):
    print("  %-18s %3d  %s" % (k, len(v), ", ".join(v[:4])))

Q = """
{
  theme(id: "gid://shopify/OnlineStoreTheme/192958988582") {
    files(filenames: ["templates/page.json"]) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } }
  }
}
"""
names = ["templates/page.json"] + ["templates/page.%s.json" % k for k in suf if k != "(none)"]
q = "{ theme(id: \"gid://shopify/OnlineStoreTheme/192958988582\") { files(first: 60, filenames: %s) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }" % json.dumps(names)
d = gql(q)["theme"]["files"]["nodes"]
for n in d:
    c = n["body"]["content"]
    print("%-40s %6d  webpage_schema=%s  faq_schema_only=%s  style_faq=%s"
          % (n["filename"], len(c), "rw-page-webpage-schema" in c, "rw-faq-schema-only" in c, "rw-style-faq" in c))
