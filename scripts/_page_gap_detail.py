# -*- coding: utf-8 -*-
"""从 dist/geo_page_schema_audit.json 里挑出页面类缺口明细。"""
import io
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(io.open(os.path.join(ROOT, "dist", "geo_page_schema_audit.json"), encoding="utf-8"))

home = [r for r in rows if r["url"].rstrip("/") == "https://reewii.com"]
print("=== 首页 types ===")
print(home[0].get("types"), "| faq:", home[0].get("faq_schema_q"), "| words:", home[0].get("words"))

pages = [r for r in rows if "/pages/" in r["url"]]
print("\n=== 缺 Breadcrumb 的页面 (%d) ===" % len([r for r in pages if not r.get("has_breadcrumb")]))
for r in pages:
    if not r.get("has_breadcrumb"):
        print("  ", r["url"])

print("\n=== 有 BlogPosting 的页面 ===")
for r in pages:
    if r.get("has_blogposting"):
        print("  ", r["url"], r.get("types"))

print("\n=== 有 ItemList 的页面 ===")
for r in pages:
    if r.get("has_itemlist"):
        print("  ", r["url"])

nofaq = [r for r in pages if not r.get("has_faqpage")]
print("\n=== 缺 FAQPage 的页面 %d，逐个 handle ===" % len(nofaq))
for r in nofaq:
    print("  %-46s words=%s" % (r["url"].replace("https://reewii.com/pages/", ""), r.get("words")))

nowp = [r for r in pages if not r.get("has_webpage")]
print("\n=== 缺 WebPage 的页面 %d ===" % len(nowp))
for r in nowp[:20]:
    print("  ", r["url"].replace("https://reewii.com/pages/", ""))
