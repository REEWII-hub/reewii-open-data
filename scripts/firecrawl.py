# -*- coding: utf-8 -*-
"""Firecrawl 客户端（reewii 工作区直连版，带 API key 的完整接口面）。

用法：
  python scripts/firecrawl.py check                      # 连通性自检
  python scripts/firecrawl.py scrape <url> [--out f]     # 抓单页 -> markdown
  python scripts/firecrawl.py search "<query>" [--limit n]
  python scripts/firecrawl.py map <url>                  # 列站点 URL（需 key）
  python scripts/firecrawl.py crawl <url> [--limit n]    # 整站抓取（需 key）
  python scripts/firecrawl.py parse <本地文件>            # 解析 PDF/文档

凭据：环境变量 FIRECRAWL_API_KEY，或 ../reewii-seo/.env、本项目 .env 里的 FIRECRAWL_API_KEY。
没有 key 时 scrape/search/parse 走官方 keyless 端点（按 IP 限速）。
出口：默认走本机代理 http://127.0.0.1:7890（美国出口 23.247.137.192）；加 --direct 直连。
"""
import argparse
import io
import json
import os
import sys
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROXY = "http://127.0.0.1:7890"
BASE = "https://api.firecrawl.dev"


def load_key():
    k = os.environ.get("FIRECRAWL_API_KEY", "").strip()
    if k:
        return k
    for p in (os.path.join(ROOT, ".env"),
              os.path.join(os.path.dirname(ROOT), "reewii-seo", ".env")):
        if not os.path.exists(p):
            continue
        try:
            txt = io.open(p, encoding="utf-8-sig").read()
        except Exception:
            continue
        for line in txt.splitlines():
            if line.strip().startswith("FIRECRAWL_API_KEY"):
                v = line.split("=", 1)[1].strip().strip('"').strip("'")
                if v:
                    return v
    return ""


def opener(direct=False):
    if direct:
        return urllib.request.build_opener(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener(urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}))


def call(path, payload, direct=False, key=""):
    url = BASE + path
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    if key:
        req.add_header("Authorization", "Bearer " + key)
    try:
        return json.loads(opener(direct).open(req, timeout=180).read().decode()), None
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "ignore")[:400]
        return None, "HTTP %s %s" % (e.code, body)
    except Exception as e:
        return None, str(e)[:300]


def cmd_check(a):
    key = load_key()
    print("key:", ("有 %s...%s" % (key[:6], key[-4:])) if key else "无（keyless）")
    r, err = call("/v2/scrape", {"url": "https://example.com", "formats": ["markdown"],
                                "onlyMainContent": True}, a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    d = r.get("data") or {}
    print("success:", r.get("success"), "| title:", (d.get("metadata") or {}).get("title"),
          "| chars:", len(d.get("markdown") or ""))
    print((d.get("markdown") or "")[:160].replace("\n", " "))
    return 0


def cmd_scrape(a):
    key = load_key()
    r, err = call("/v2/scrape", {"url": a.url, "formats": ["markdown"], "onlyMainContent": True},
                  a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    d = r.get("data") or {}
    md = d.get("markdown") or ""
    head = d.get("metadata") or {}
    print("title:", head.get("title"), "| chars:", len(md))
    if a.out:
        io.open(a.out, "w", encoding="utf-8").write(md)
        print("saved ->", a.out)
    else:
        print(md[:3000])
    return 0


def cmd_search(a):
    key = load_key()
    r, err = call("/v2/search", {"query": a.query, "limit": a.limit}, a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    for it in ((r.get("data") or {}).get("web") or []):
        print("-", it.get("title"), "\n  ", it.get("url"))
    return 0


def cmd_map(a):
    key = load_key()
    if not key:
        print("FAIL 需要 FIRECRAWL_API_KEY")
        return 1
    r, err = call("/v2/map", {"url": a.url, "limit": a.limit}, a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    links = r.get("links") or []
    print("links:", len(links))
    for l in links[:a.limit]:
        print("  ", l if isinstance(l, str) else l.get("url"))
    return 0


def cmd_crawl(a):
    key = load_key()
    if not key:
        print("FAIL 需要 FIRECRAWL_API_KEY")
        return 1
    r, err = call("/v2/crawl", {"url": a.url, "limit": a.limit,
                                "scrapeOptions": {"formats": ["markdown"], "onlyMainContent": True}},
                  a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    print(json.dumps(r)[:500])
    return 0


def cmd_parse(a):
    key = load_key()
    b64 = __import__("base64").b64encode(io.open(a.path, "rb").read()).decode()
    r, err = call("/v2/parse", {"file": "data:application/pdf;base64," + b64,
                               "formats": ["markdown"]}, a.direct, key)
    if err:
        print("FAIL", err)
        return 1
    print(json.dumps(r)[:2000])
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["check", "scrape", "search", "map", "crawl", "parse"])
    ap.add_argument("arg", nargs="?", default="")
    ap.add_argument("--out", default="")
    ap.add_argument("--limit", type=int, default=5)
    ap.add_argument("--direct", action="store_true")
    a = ap.parse_args()
    a.url = a.arg
    a.query = a.arg
    a.path = a.arg
    fn = {"check": cmd_check, "scrape": cmd_scrape, "search": cmd_search,
          "map": cmd_map, "crawl": cmd_crawl, "parse": cmd_parse}[a.cmd]
    return fn(a)


if __name__ == "__main__":
    sys.exit(main())
