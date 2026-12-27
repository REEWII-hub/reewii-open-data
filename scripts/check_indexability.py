# -*- coding: utf-8 -*-
"""Indexability sweep for every mirror page + Substack posts.

For each URL: HTTP status, size, meta robots, canonical, reewii.com anchors,
nofollow count, and whether the host's sitemap.xml lists the page.
"""
import re
import ssl
import json
import urllib.request
import urllib.error

PROXY = "http://127.0.0.1:7890"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

CTX = ssl.create_default_context()
CTX.check_hostname = False
CTX.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=CTX),
)

PAGES = [
    ("GitHub Pages", "https://reewii-hub.github.io/reewii-open-data/"),
    ("Netlify", "https://reewii-open-data-explorer.netlify.app/"),
    ("HF Space", "https://reewii-reewii-open-data-explorer.static.hf.space/index.html"),
    ("Render", "https://reewii-open-data.onrender.com/"),
    ("CF Pages", "https://reewii-open-data.pages.dev/"),
    ("Neocities", "https://reewii-open-data.neocities.org/"),
    ("Weebly", "https://reewii-open-data.weebly.com/open-data.html"),
    ("Vercel", "https://reewii-open-data-explorer.vercel.app/"),
    ("Strikingly", "https://reewii-open-data.mystrikingly.com/"),
    ("Google Sites", "https://sites.google.com/view/reewii-open-data"),
    ("Substack home", "https://reewiiin.substack.com/"),
    ("SS tables", "https://reewiiin.substack.com/p/24-furniture-sizing-tables-free-to"),
    ("SS bedroom", "https://reewiiin.substack.com/p/how-much-floor-space-a-bedroom-really"),
    ("SS living", "https://reewiiin.substack.com/p/living-room-dimensions-that-decide"),
    ("SS dining", "https://reewiiin.substack.com/p/dining-room-fit-table-chair-and-walkway"),
    ("SS kitchen", "https://reewiiin.substack.com/p/kitchen-aisle-island-and-laundry"),
    ("SS bath", "https://reewiiin.substack.com/p/bathroom-and-closet-clearances-people"),
]

SITEMAPS = {
    "GitHub Pages": "https://reewii-hub.github.io/reewii-open-data/sitemap.xml",
    "Netlify": "https://reewii-open-data-explorer.netlify.app/sitemap.xml",
    "Render": "https://reewii-open-data.onrender.com/sitemap.xml",
    "CF Pages": "https://reewii-open-data.pages.dev/sitemap.xml",
    "Neocities": "https://reewii-open-data.neocities.org/sitemap.xml",
    "Weebly": "https://reewii-open-data.weebly.com/sitemap.xml",
    "Vercel": "https://reewii-open-data-explorer.vercel.app/sitemap.xml",
    "Strikingly": "https://reewii-open-data.mystrikingly.com/sitemap.xml",
    "Substack home": "https://reewiiin.substack.com/sitemap.xml",
}


def get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    with OP.open(req, timeout=timeout) as r:
        return r.status, r.read()


def check_sitemap(host):
    sm = SITEMAPS.get(host)
    if not sm:
        return "n/a"
    try:
        st, body = get(sm, 40)
        txt = body.decode("utf-8", "ignore")
        locs = re.findall(r"<loc>([^<]+)</loc>", txt)
        # nested sitemap index
        if not locs or all(l.endswith(".xml") for l in locs[:1]):
            return "index(%d)" % len(locs)
        return "urls=%d" % len(locs)
    except Exception as e:
        return "ERR:" + type(e).__name__


rows = []
for host, url in PAGES:
    row = {"host": host, "url": url}
    try:
        st, body = get(url)
        html = body.decode("utf-8", "ignore")
        row["status"] = st
        row["size"] = len(body)
        m = re.search(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']+)', html, re.I)
        row["robots"] = (m.group(1).lower() if m else "")
        row["noindex"] = "noindex" in row["robots"]
        c = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', html, re.I)
        row["canonical"] = c.group(1) if c else ""
        anchors = re.findall(r'<a\s[^>]*href=["\'](https://reewii\.com[^"\']*)["\']', html, re.I)
        row["anchors"] = len(anchors)
        row["nofollow"] = len(re.findall(r"rel=[\"'][^\"']*nofollow", html, re.I))
        row["sitemap"] = check_sitemap(host)
    except urllib.error.HTTPError as e:
        row["status"] = e.code
        row["size"] = 0
        row["robots"] = ""
        row["noindex"] = None
        row["canonical"] = ""
        row["anchors"] = 0
        row["nofollow"] = 0
        row["sitemap"] = check_sitemap(host)
    except Exception as e:
        row["status"] = "ERR:" + type(e).__name__
        row["size"] = 0
        row["robots"] = ""
        row["noindex"] = None
        row["canonical"] = ""
        row["anchors"] = 0
        row["nofollow"] = 0
        row["sitemap"] = check_sitemap(host)
    rows.append(row)

hdr = "%-14s %-6s %-8s %-8s %-5s %-5s %-12s %s" % ("SITE", "HTTP", "BYTES", "NOINDEX", "A", "NF", "SITEMAP", "CANONICAL")
print(hdr)
print("-" * len(hdr))
for r in rows:
    print("%-14s %-6s %-8s %-8s %-5s %-5s %-12s %s" % (
        r["host"], r["status"], r["size"], str(r["noindex"]), r["anchors"], r["nofollow"],
        r["sitemap"], (r["canonical"][:58] or "-")))

out = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\indexability.json"
import os
os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)
print("\nsaved", out)
