# -*- coding: utf-8 -*-
"""全站非商品页 GEO schema 覆盖体检：集合 / 文章 / 页面 / 首页。

对每个 URL 抓线上 HTML，统计：
  - JSON-LD 各块 @type 集合
  - FAQPage 的 Question 数（schema）与页面可见 FAQ 条数（.faq 触发元素粗略计）
  - BreadcrumbList 的 ListItem 数
  - CollectionPage / ItemList / BlogPosting / Article / WebPage / Organization / WebSite
  - 正文可见词数（strip 标签后粗略）
输出 dist/geo_page_schema_audit.json + 控制台缺口汇总。
"""
import io
import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.request import ProxyHandler, Request, build_opener

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "geo_page_schema_audit.json")
OP = build_opener(ProxyHandler({}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "text/html",
      "Cache-Control": "no-cache"}
HOME = "https://reewii.com/"


def fetch(u, tries=2, t=60):
    last = ""
    for _ in range(tries):
        try:
            r = OP.open(Request(u, headers=UA), timeout=t)
            return r.status, r.read().decode("utf-8", "ignore")
        except Exception as e:
            last = "%s %s" % (getattr(e, "code", "ERR"), str(e)[:60])
    return last, ""


def sitemap_urls(shard):
    st, body = fetch(shard)
    if st != 200:
        return []
    return [l.replace("&amp;", "&") for l in re.findall(r"<loc>([^<]+)</loc>", body)]


def types_of(o, acc):
    if isinstance(o, dict):
        t = o.get("@type")
        if isinstance(t, str):
            acc.add(t)
        elif isinstance(t, list):
            acc.update(x for x in t if isinstance(x, str))
        for v in o.values():
            types_of(v, acc)
    elif isinstance(o, list):
        for v in o:
            types_of(v, acc)
    return acc


def analyze(u):
    st, html = fetch(u)
    rec = {"url": u, "status": st}
    if st != 200:
        rec["error"] = html
        return rec
    types, faq_q, crumbs = set(), 0, 0
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        try:
            d = json.loads(m.group(1).strip())
        except Exception:
            continue
        types_of(d, types)
        stack = [d]
        while stack:
            n = stack.pop()
            if isinstance(n, dict):
                t = n.get("@type")
                if t == "Question":
                    faq_q += 1
                if t == "ListItem":
                    crumbs += 1
                stack.extend(n.values())
            elif isinstance(n, list):
                stack.extend(n)
    body = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    body = re.sub(r"(?s)<[^>]+>", " ", body)
    body = re.sub(r"&[a-z#0-9]+;", " ", body)
    words = len(re.findall(r"[A-Za-z][A-Za-z'-]+", body))
    rec.update({
        "types": sorted(types),
        "faq_schema_q": faq_q,
        "listitems": crumbs,
        "words": words,
        "has_faqpage": "FAQPage" in types,
        "has_breadcrumb": "BreadcrumbList" in types,
        "has_collectionpage": "CollectionPage" in types,
        "has_itemlist": "ItemList" in types,
        "has_blogposting": any(t in types for t in ("BlogPosting", "Article", "NewsArticle")),
        "has_webpage": "WebPage" in types,
        "h1": (re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S or re.I) or [None, ""])[1].strip()[:90]
        if re.search(r"<h1", html) else "",
    })
    return rec


def main():
    COL = int(os.environ.get("GEO_COL", "80"))
    ART = int(os.environ.get("GEO_ART", "80"))
    shards = [("collection", HOME.rstrip("/") + "/sitemap_collections_1.xml?from=677395923238&to=687017558310"),
              ("collection", HOME.rstrip("/") + "/sitemap_collections_2.xml?from=687017591078&to=687272591654"),
              ("article", HOME.rstrip("/") + "/sitemap_articles_1.xml"),
              ("page", HOME.rstrip("/") + "/sitemap_pages_1.xml?from=167158907174&to=173705429286")]
    buckets = {"collection": [], "article": [], "page": []}
    for kind, s in shards:
        got = sitemap_urls(s)
        print("  %-46s %4d urls (%s)" % (s.split("/")[-1][:44], len(got), kind), flush=True)
        buckets[kind] += got
    urls = [HOME]
    urls += buckets["page"]
    urls += buckets["article"][:ART]
    urls += buckets["collection"][:COL]
    urls = list(dict.fromkeys(urls))
    print("待检 URL: %d（collections 全量 %d 取 %d / articles 全量 %d 取 %d / pages 全量 %d）"
          % (len(urls), len(buckets["collection"]), min(COL, len(buckets["collection"])),
             len(buckets["article"]), min(ART, len(buckets["article"])), len(buckets["page"])), flush=True)

    rows, done = [], [0]
    with ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(analyze, u): u for u in urls}
        for fut in as_completed(futs):
            try:
                rows.append(fut.result())
            except Exception as e:
                rows.append({"url": futs[fut], "status": "EXC", "error": str(e)[:60]})
            done[0] += 1
            if done[0] % 20 == 0:
                print("  进度 %d/%d" % (done[0], len(urls)), flush=True)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with io.open(OUT, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=1)
    print("->", OUT, flush=True)

    ok = [r for r in rows if r.get("status") == 200]
    print("抓取成功 %d / %d" % (len(ok), len(rows)), flush=True)
    _report(rows)


def _report(rows):
    def k(r):
        if r["url"].rstrip("/") == HOME.rstrip("/"):
            return "home"
        for seg, name in (("/collections/", "collection"), ("/blogs/", "article"), ("/pages/", "page")):
            if seg in r["url"]:
                return name
        return "other"

    groups = {}
    for r in rows:
        groups.setdefault(k(r), []).append(r)
    print("\n=== 按类型 ===")
    for g, rs in groups.items():
        good = [r for r in rs if r.get("status") == 200]
        print("\n[%s] %d 页（抓取失败 %d）" % (g, len(rs), len(rs) - len(good)))
        if not good:
            continue
        for flag, label in (("has_faqpage", "FAQPage"), ("has_breadcrumb", "Breadcrumb"),
                            ("has_itemlist", "ItemList"), ("has_collectionpage", "CollectionPage"),
                            ("has_blogposting", "BlogPosting"), ("has_webpage", "WebPage")):
            n = sum(1 for r in good if r.get(flag))
            print("   %-16s %d/%d" % (label, n, len(good)))
        low = sorted((r for r in good if r.get("words", 0) < 300), key=lambda r: r.get("words", 0))
        if low:
            print("   正文 <300 词: %d 页（最薄 3 个）：" % len(low))
            for r in low[:3]:
                print("      %4d 词  %s" % (r.get("words", 0), r["url"]))
        nofaq = [r for r in good if not r.get("has_faqpage")]
        if nofaq and g in ("collection", "article"):
            print("   缺 FAQPage: %d 页" % len(nofaq))
            for r in nofaq[:6]:
                print("      ", r["url"])
        if g == "article":
            for r in good:
                if not r.get("has_blogposting"):
                    print("      缺 BlogPosting:", r["url"])
    bad = [r for r in rows if r.get("status") != 200]
    if bad:
        print("\n=== 抓取失败 %d ===" % len(bad))
        for r in bad[:10]:
            print("  %s %s" % (r.get("status"), r["url"]))


if __name__ == "__main__":
    main()
