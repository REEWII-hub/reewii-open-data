# -*- coding: utf-8 -*-
"""GEO/SEO 结构化数据体检：抽查集合页 / 商品页 / 文章页 / 数据页的 JSON-LD 与关键前台元素。

只看 AI 引擎真正会读的东西：
- JSON-LD 里有哪些 @type（Organization / WebSite / Product / BreadcrumbList / FAQPage / Dataset / BlogPosting）
- FAQ 条数（GEO 里 FAQPage 是最容易被摘的块）
- canonical 是否自指、是否 noindex
- 答案块是否真的渲染在正文
"""
import json
import re
import sys
import urllib.request

CLEAN = urllib.request.build_opener(urllib.request.ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Cache-Control": "no-cache"}

TARGETS = [
    ("集合-主推", "https://reewii.com/collections/sofa-sizes-collection"),
    ("集合-沙发", "https://reewii.com/collections/living-room-sofas"),
    ("集合-餐椅", "https://reewii.com/collections/dining-chairs"),
    ("集合-地毯", "https://reewii.com/collections/rugs"),
    ("数据页", "https://reewii.com/pages/sofa-sizes"),
    ("数据页", "https://reewii.com/pages/mattress-sizes"),
    ("决策页", "https://reewii.com/pages/rug-size-for-living-room"),
]


def grab(url):
    try:
        r = CLEAN.open(urllib.request.Request(url, headers=UA), timeout=45)
        return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except Exception as e:
        return None, str(e)


def ld_blocks(html):
    out = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         html, re.S | re.I):
        raw = m.group(1).strip()
        try:
            j = json.loads(raw)
        except Exception:
            out.append({"_PARSE_ERROR": raw[:120]})
            continue
        items = j if isinstance(j, list) else [j]
        for it in items:
            if isinstance(it, dict) and "@graph" in it:
                out.extend([x for x in it["@graph"] if isinstance(x, dict)])
            elif isinstance(it, dict):
                out.append(it)
    return out


print("%-10s %-46s %-6s %-8s %s" % ("type", "url", "code", "words", "json-ld @types"))
print("-" * 130)
summary = []
for kind, url in TARGETS:
    st, html = grab(url)
    if st != 200 or not html:
        print("%-10s %-46s %-6s %s" % (kind, url[-46:], st, "FETCH FAIL"))
        continue
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    words = len(text.split())
    blocks = ld_blocks(html)
    types = []
    faq_n = 0
    for b in blocks:
        t = b.get("@type")
        t = ",".join(t) if isinstance(t, list) else t
        if t:
            types.append(t)
        if t == "FAQPage":
            faq_n += len((b.get("mainEntity") or []))
    canon = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)', html, re.I)
    robots = re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\']([^"\']+)', html, re.I)
    noindex = robots and "noindex" in robots.group(1).lower()
    print("%-10s %-46s %-6s %-8s %s" % (kind, url.replace("https://reewii.com", ""),
                                        st, words, ", ".join(sorted(set(types))) or "NONE"))
    print("           canonical=%s%s  faq_items=%d" % (
        (canon.group(1) if canon else "MISSING")[:70], "  NOINDEX" if noindex else "", faq_n))
    summary.append({"kind": kind, "url": url, "words": words,
                    "types": sorted(set(types)), "faq": faq_n,
                    "canonical": canon.group(1) if canon else None,
                    "noindex": bool(noindex)})

with open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\schema_audit.json",
          "w", encoding="utf-8") as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=2)
print("\n-> dist/schema_audit.json")
