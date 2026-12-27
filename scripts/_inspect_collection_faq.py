# -*- utf-8 -*-
"""看一个集合页的 FAQ 到底长什么样：schema 条数、可见标记、以及主题里有哪些 faq 相关文件。"""
import io, json, re, sys, urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql  # noqa

OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 Chrome/120", "Cache-Control": "no-cache"}
html = OP.open(urllib.request.Request("https://reewii.com/collections/outdoor?cb=chk1", headers=UA),
               timeout=120).read().decode("utf-8", "ignore")
print("bytes", len(html))
for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
    try:
        o = json.loads(m.group(1).strip())
    except Exception:
        continue
    t = o.get("@type")
    if t in ("FAQPage", ["FAQPage"]):
        me = o.get("mainEntity") or []
        print("FAQPage mainEntity:", len(me))
        for q in me[:6]:
            print("   Q:", (q.get("name") or "")[:80])
print("\n可见 <details> 数量:", html.count("<details"))
for kw in ("rw-faq", "faq", "Frequently", "frequently asked"):
    print("%-18s %d" % (kw, html.count(kw)))

Q = """query($id:ID!){ theme(id:$id){ files(first:250){ nodes{ filename } } } }"""
names = [n["filename"] for n in gql(Q, {"id": "gid://shopify/OnlineStoreTheme/192958988582"})["theme"]["files"]["nodes"]]
print("\n含 faq 的主题文件:")
for n in names:
    if "faq" in n.lower():
        print("  ", n)
