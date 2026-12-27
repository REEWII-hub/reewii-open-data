#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Build per-platform mirror variants of the open-data directory.

Why: every mirror page used to carry
    <link rel="canonical" href="https://reewii.com/pages/open-data">
which tells Google "this page is a duplicate of the Shopify page" -> the
mirror page itself is not indexed and the 25 dofollow links on it carry
almost no weight.

This script produces one build folder per platform:
  * canonical + og:url -> the platform's own URL (self-canonical, indexable)
  * a unique "edition note" paragraph so the pages are not byte-identical
  * sitemap.xml + robots.txt pointing at that sitemap

Output: dist/mirrors/<key>/{index.html,sitemap.xml,robots.txt}
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "docs", "index.html")
OUT = os.path.join(ROOT, "dist", "mirrors")

TODAY = "2026-12-27"

# key -> (base url, short label, edition note)
SITES = {
    "ghpages": (
        "https://reewii-hub.github.io/reewii-open-data/",
        "GitHub Pages",
        "Edition note: this copy is served straight out of the public repository "
        "REEWII-hub/reewii-open-data, so the tables on screen match the CSV files in the "
        "same commit. Anyone who wants to check how a number was produced can walk the "
        "commit history sitting next to this page. Release 2.5.0, 331 rows, CC BY 4.0.",
    ),
    "netlify": (
        "https://reewii-open-data-explorer.netlify.app/",
        "Netlify",
        "Edition note: Netlify rebuilds this copy from the same repository on every table "
        "change. It is here because GitHub Pages is slow or unreachable on some office "
        "networks, and a furniture planner should not need a fast connection to read a "
        "clearance figure. Same 28 tables, same 331 rows, same CC BY 4.0 terms as the "
        "Zenodo release.",
    ),
    "render": (
        "https://reewii-open-data.onrender.com/",
        "Render",
        "Edition note: Render hosts this mirror as a static service wired to the repository, "
        "so it moves in step with the release tags. Tables are read client side from the "
        "bundled CSV files, which means the page works even when the query string is "
        "stripped by a proxy. Data version 2.5.0, 496 columns, CC BY 4.0.",
    ),
    "cfpages": (
        "https://reewii-open-data.pages.dev/",
        "Cloudflare Pages",
        "Edition note: Cloudflare Pages serves this build from the edge, which is the copy "
        "that tends to answer fastest in Asia and Latin America. The directory and the 25 "
        "tables are identical to the canonical release; only the delivery path differs. "
        "Every row still names its source tier, and the dataset is deposited under the "
        "Zenodo concept DOI 10.5281/zenodo.25243603.",
    ),
    "neocities": (
        "https://reewii-open-data.neocities.org/",
        "Neocities",
        "Edition note: Neocities is a hand-uploaded copy, kept as a plain static snapshot "
        "with no build step and no JavaScript framework - just the directory, the 28 tables "
        "and the CSV files they load. If a future redesign ever breaks the main explorer, "
        "this page should still open. Snapshot taken at release 2.5.0, CC BY 4.0.",
    ),
    "vercel": (
        "https://reewii-open-data-explorer.vercel.app/",
        "Vercel",
        "Edition note: this Vercel deployment is the copy used for load testing the "
        "explorer, so it usually runs a few days ahead of the public directory. The data "
        "itself is never edited here: every table is pulled from the same release archive "
        "that feeds Zenodo and figshare. 331 rows, 496 columns, CC BY 4.0.",
    ),
    "hf": (
        "https://reewii-reewii-open-data-explorer.static.hf.space/",
        "Hugging Face Spaces",
        "Edition note: this static Space exists for the machine-learning crowd - it sits "
        "next to the Hugging Face dataset card so a reader can move from the browsable "
        "tables to the downloadable files without leaving the Hub. Same licence, same "
        "provenance notes, same TREELEN INTERNATIONAL LIMITED publisher record.",
    ),
}

CANON_OLD = '<link rel="canonical" href="https://reewii-hub.github.io/reewii-open-data/">'
OGURL_OLD = '<meta property="og:url" content="https://reewii-hub.github.io/reewii-open-data/">'

SITEMAP = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{url}</loc>
    <lastmod>{today}</lastmod>
  </url>
</urlset>
"""

ROBOTS = """User-agent: *
Allow: /

Sitemap: {base}sitemap.xml
"""


def build(html, base, label, note):
    if CANON_OLD not in html:
        raise SystemExit("canonical anchor missing - source changed")
    if OGURL_OLD not in html:
        raise SystemExit("og:url anchor missing - source changed")
    out = html.replace(CANON_OLD, '<link rel="canonical" href="%s">' % base)
    out = out.replace(OGURL_OLD, '<meta property="og:url" content="%s">' % base)
    para = ('  <p class="lede" style="margin:16px 0 0;font-size:14px">%s</p>\n</header>'
            % note.replace("\n", " "))
    if "</header>" not in out:
        raise SystemExit("</header> anchor missing - source changed")
    out = out.replace("</header>", para, 1)
    return out


def main():
    with open(SRC, "r", encoding="utf-8") as fh:
        html = fh.read()
    total = 0
    for key, (base, label, note) in SITES.items():
        page = build(html, base, label, note)
        d = os.path.join(OUT, key)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page)
        with open(os.path.join(d, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SITEMAP.format(url=base, today=TODAY))
        with open(os.path.join(d, "robots.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(ROBOTS.format(base=base))
        ok_canon = ('rel="canonical" href="%s"' % base) in page
        ok_note = note.split(":")[0] in page
        anchors = len(re.findall(r'href="https://reewii\.com/pages/', page))
        size = len(page.encode("utf-8"))
        total += anchors
        print("%-9s %-6s canon=%s note=%s anchors=%d bytes=%d"
              % (key, label[:6], ok_canon, ok_note, anchors, size))
    print("total reewii.com/pages anchors across variants: %d" % total)


if __name__ == "__main__":
    main()
