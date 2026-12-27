# -*- utf-8 -*-
"""全站 127 个页面结构化数据体检：逐页抓 HTML，统计 schema 类型 / canénical / title / desc / H1。

输出 dist/pages_schema_matrix.json
"""
import gzip, io, json, os, re, sys, time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, "dist")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120 Safari/537.36",
      "Accept-Encoding": "gzip"}


def get(url):
    o = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    r = o.open(urllib.request.Request(url, headers=UA), timeout=120)
    b = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        b = gzip.decompress(b)
    return r.geturl(), r.status, b.decode("utf-8", "replace")


def sitemap_pages():
    idx = get("https://reewii.com/sitemap.xml")[2]
    subs = [u.replace("&amp;", "&") for u in re.findall(r"<loc>(.*?)</loc>", idx)]
    pages = [u for u in subs if "sitemap_pages_" in u]
    urls = []
    for u in pages:
        body = get(u)[2]
        urls += re.findall(r"<loc>(.*?)</loc>", body)
    return [x.replace("&amp;", "&") for x in urls]


def probe(u):
    row = {"url": u}
    try:
        final, st, h = get(u + ("&" if "?" in u else "?") + "cb=61")
    except Exception as e:
        row["error"] = str(e)[:80]
        return row
    row["status"] = st
    row["final"] = final
    # schema blocks
    types = set()
    bad = 0
    for m in re.finditer(r'<script[^>]+application/ld\+json[^>]*>([\s\S]*?)</script>', h):
        txt = m.group(1).strip()
        try:
            d = json.loads(txt)
        except Exception:
            bad += 1
            continue
        stack = d if isinstance(d, list) else [d]
        while stack:
            x = stack.pop()
            if isinstance(x, dict):
                t = x.get("@type")
                if isinstance(t, list):
                    types.update(t)
                elif t:
                    types.add(t)
                for v in x.values():
                    if isinstance(v, (dict, list)):
                        stack.append(v)
            elif isinstance(x, list):
                stack.extend(x)
    row["jsonld_bad"] = bad
    for want in ("FAQPage", "WebPage", "BreadcrumbList", "Organization", "Product", "ItemList", "CollectionPage", "Article", "ContactPage", "AboutPage", "TechArticle", "Dataset"):
        row[want] = want in types
    row["types"] = sorted(types)
    m = re.search(r'<link rel="canonical" href="([^"]*)"', h)
    row["canonical"] = m.group(1) if m else None
    m = re.search(r"<title>(.*?)</title>", h, re.S)
    row["title"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
    row["title_len"] = len(row["title"] or "")
    m = re.search(r'<meta name="description" content="([^"]*)"', h)
    row["desc"] = m.group(1)[:200] if m else None
    row["desc_len"] = len(row["desc"] or "")
    row["h1"] = len(re.findall(r"<h1[ >]", h))
    row["chars"] = len(h)
    return row


def main():
    pages = sitemap_pages()
    print("sitemap 页面数:", len(pages))
    rows = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        for i, r in enumerate(ex.map(probe, pages), 1):
            rows.append(r)
            if i % 25 == 0:
                print("  ...", i)
    io.open(os.path.join(DIST, "pages_schema_matrix.json"), "w", encoding="utf-8").write(
        json.dumps(rows, ensure_ascii=False, indent=1))
    ok = [r for r in rows if r.get("status") == 200]
    print("\n200 页面:", len(ok), "/", len(rows))
    for k in ("FAQPage", "WebPage", "BreadcrumbList", "Product", "Organization", "ItemList", "CollectionPage", "Article", "ContactPage", "AboutPage", "TechArticle", "Dataset"):
        n = sum(1 for r in ok if r.get(k))
        miss = [r["url"].replace("https://reewii.com", "") for r in ok if not r.get(k)]
        print("  %-15s %3d/%3d" % (k, n, len(ok)), "| 缺:", ", ".join(miss[:6]) if miss else "-")
    bad = [r["url"].replace("https://reewii.com", "") for r in ok if r.get("jsonld_bad")]
    print("  JSON-LD 解析失败:", len(bad), bad[:5])
    noncanon = [r["url"].replace("https://reewii.com", "") for r in ok if not r.get("canonical")]
    print("  无 canonical:", len(noncanon), noncanon[:5])
    print("  H1!=1:", sum(1 for r in ok if r.get("h1") != 1))
    print("  desc 缺失:", sum(1 for r in ok if not r.get("desc")), "| desc>160:", sum(1 for r in ok if r.get("desc_len", 0) > 160))
    print("  title>65:", sum(1 for r in ok if r.get("title_len", 0) > 65))


if __name__ == "__main__":
    main()
