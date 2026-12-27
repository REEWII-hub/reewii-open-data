#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Audit the 25 reewii.com data pages for on-page SEO/GEO basics.

Checks, per page: HTTP status, <title> length, meta description length,
canonical (self-referencing?), meta robots, JSON-LD @types, H1 count,
FAQPage question count, internal links to other /pages/ targets, body words.
"""
import json
import os
import re
import sys
import urllib.error
import urllib.request

PROXY = "http://127.0.0.1:7890"
OPENER = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
)

PAGES = [
    "open-data", "furniture-clearance-dimensions", "mattress-sizes", "sofa-sizes",
    "dining-table-sizes", "closet-depth-sizes", "rug-sizes", "coffee-table-sizes",
    "tv-size-viewing-distance", "kitchen-island-aisle-width", "desk-chair-clearance",
    "bookshelf-depth-sizes", "curtain-rod-length", "dresser-clearance",
    "nightstand-height", "sideboard-depth", "wall-art-hanging-height",
    "doorway-stair-clearance", "bar-stool-height", "bedroom-circulation",
    "bathroom-vanity-clearance", "crib-clearance", "dining-chair-pullout",
    "laundry-clearance", "closet-aisle",
]

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "reewii-page-audit.json")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; reewii-audit)"})
    with OPENER.open(req, timeout=45) as r:
        return r.status, r.read().decode("utf-8", "replace")


def strip_tags(html):
    html = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", html)
    html = re.sub(r"(?s)<[^>]+>", " ", html)
    return re.sub(r"\s+", " ", html)


def audit(slug):
    url = "https://reewii.com/pages/" + slug
    row = {"slug": slug, "url": url}
    try:
        status, html = get(url)
    except urllib.error.HTTPError as e:
        row["status"] = e.code
        return row
    except Exception as e:
        row["status"] = "ERR:%s" % type(e).__name__
        return row
    row["status"] = status

    m = re.search(r"(?is)<title>(.*?)</title>", html)
    title = re.sub(r"\s+", " ", m.group(1)).strip() if m else ""
    row["title"] = title
    row["title_len"] = len(title)

    m = re.search(r'(?is)<meta[^>]+name="description"[^>]+content="([^"]*)"', html)
    desc = m.group(1).strip() if m else ""
    row["desc_len"] = len(desc)

    m = re.search(r'(?is)<link[^>]+rel="canonical"[^>]+href="([^"]+)"', html)
    canon = m.group(1) if m else ""
    row["canonical"] = canon
    row["canonical_self"] = canon.rstrip("/").endswith("/pages/" + slug)

    m = re.search(r'(?is)<meta[^>]+name="robots"[^>]+content="([^"]*)"', html)
    row["robots"] = m.group(1) if m else ""

    types = []
    faq_q = 0
    for block in re.findall(r'(?is)<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        stack = [data]
        while stack:
            cur = stack.pop()
            if isinstance(cur, list):
                stack.extend(cur)
            elif isinstance(cur, dict):
                t = cur.get("@type")
                if isinstance(t, str):
                    types.append(t)
                elif isinstance(t, list):
                    types.extend([x for x in t if isinstance(x, str)])
                if cur.get("@type") == "FAQPage":
                    faq_q += len(cur.get("mainEntity") or [])
                stack.extend(v for v in cur.values() if isinstance(v, (dict, list)))
    row["schema"] = sorted(set(types))
    row["faq_q"] = faq_q

    row["h1_count"] = len(re.findall(r"(?i)<h1[ >]", html))
    others = set(re.findall(r'href="(?:https://reewii\.com)?/pages/([a-z0-9\-]+)"', html))
    others.discard(slug)
    row["internal_pages"] = len(others)
    row["words"] = len(strip_tags(html).split())
    return row


def main():
    rows = []
    for slug in PAGES:
        r = audit(slug)
        rows.append(r)
        print("%-30s %s title=%-3s desc=%-3s canon=%s faq=%s words=%s"
              % (slug,
                 r.get("status"),
                 r.get("title_len", "-"),
                 r.get("desc_len", "-"),
                 "ok" if r.get("canonical_self") else ("NO" if r.get("canonical") else "none"),
                 r.get("faq_q", "-"),
                 r.get("words", "-")))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)
    print("\nsaved", OUT)

    bad_title = [r["slug"] for r in rows if isinstance(r.get("title_len"), int) and r["title_len"] > 60]
    bad_desc = [r["slug"] for r in rows if isinstance(r.get("desc_len"), int) and not (120 <= r["desc_len"] <= 165)]
    no_canon = [r["slug"] for r in rows if r.get("canonical_self") is False]
    no_faq = [r["slug"] for r in rows if r.get("faq_q", 0) == 0]
    thin = [r["slug"] for r in rows if isinstance(r.get("words"), int) and r["words"] < 400]
    print("\nsummary")
    print("  title>60      :", len(bad_title), bad_title[:8])
    print("  desc not 120-165:", len(bad_desc), bad_desc[:8])
    print("  canonical off :", len(no_canon), no_canon[:8])
    print("  no FAQPage    :", len(no_faq), no_faq[:8])
    print("  words<400     :", len(thin), thin[:8])


if __name__ == "__main__":
    main()
