# -*- coding: utf-8 -*-
"""全量审计 127 个 /pages/* 的结构化数据：BreadcrumbList / WebPage 族 / FAQPage / 正文词数。

输出 dist/pages_schema_audit.json，并打印缺口清单。
"""
import io, json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor

PAGES = json.load(io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json", encoding="utf-8"))
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_schema_audit.json"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36", "Cache-Control": "no-cache"}
WEBPAGE_FAMILY = ("WebPage", "FAQPage", "AboutPage", "ContactPage", "CollectionPage", "ItemPage",
                  "Article", "TechArticle", "BlogPosting", "Dataset", "SearchResultsPage")


def one(p):
    h = p["handle"]
    try:
        html = OP.open(urllib.request.Request("https://reewii.com/pages/%s?cb=aud" % h, headers=UA),
                       timeout=120).read().decode("utf-8", "ignore")
    except Exception as e:
        return {"handle": h, "title": p["title"], "error": str(e)[:60]}
    types = []
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            o = json.loads(m.group(1).strip())
        except Exception:
            continue
        stack = [o]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if isinstance(t, list):
                    types += t
                elif t:
                    types.append(t)
                stack += [v for v in x.values() if isinstance(v, (dict, list))]
            elif isinstance(x, list):
                stack += x
    body = re.sub(r"(?is)<(script|style|svg).*?</\1>", " ", html)
    body = re.sub(r"(?s)<[^>]+>", " ", body)
    text = re.sub(r"\s+", " ", body).strip()
    return {"handle": h, "title": p["title"], "tpl": p["templateSuffix"] or "",
            "types": sorted(set(types)), "breadcrumb": "BreadcrumbList" in types,
            "webpage": any(t in types for t in WEBPAGE_FAMILY), "faq": "FAQPage" in types,
            "chars": len(text), "bytes": len(html)}


with ThreadPoolExecutor(max_workers=8) as ex:
    res = list(ex.map(one, PAGES))

json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
errs = [r for r in res if "error" in r]
print("pages:", len(res), "fetch errors:", len(errs))
for e in errs:
    print("  ERR", e["handle"], e["error"])

print("\nbreadcrumb 缺:", sum(1 for r in res if "error" not in r and not r["breadcrumb"]))
for r in res:
    if "error" not in r and not r["breadcrumb"]:
        print("  no-breadcrumb %-40s %s" % (r["handle"], r["tpl"] or "(default)"))

print("\nwebpage 族缺:", sum(1 for r in res if "error" not in r and not r["webpage"]))
for r in res:
    if "error" not in r and not r["webpage"]:
        print("  no-webpage  %-40s %s  chars=%d types=%s" % (r["handle"], r["tpl"] or "(default)", r["chars"], r["types"]))

print("\nfaq:", sum(1 for r in res if "error" not in r and r["faq"]))
print("done ->", OUT)
