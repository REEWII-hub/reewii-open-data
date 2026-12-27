# -*- coding: utf-8 -*-
"""夜间体检：10 个镜像站 + reewii 25 个数据页的关键信号一次跑完"""
import os, io, json, re, sys
import requests

PROXY = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

MIRRORS = [
    "https://reewii-hub.github.io/reewii-open-data/",
    "https://reewii-open-data-explorer.netlify.app/",
    "https://reewii-reewii-open-data-explorer.static.hf.space/",
    "https://reewii-open-data.onrender.com/",
    "https://reewii-open-data.pages.dev/",
    "https://reewii-open-data.neocities.org/",
    "https://reewii-open-data.weebly.com/open-data.html",
    "https://reewii-open-data-explorer.vercel.app/",
    "https://reewii-open-data.mystrikingly.com/",
    "https://sites.google.com/view/reewii-open-data",
]

PAGES = [
    "furniture-clearance-dimensions", "mattress-sizes", "sofa-sizes", "dining-table-sizes",
    "closet-depth-sizes", "rug-sizes", "coffee-table-sizes", "tv-size-viewing-distance",
    "kitchen-island-aisle-width", "desk-chair-clearance", "bookshelf-depth-sizes",
    "curtain-rod-length", "dresser-clearance", "nightstand-height", "sideboard-depth",
    "wall-art-hanging-height", "doorway-stair-clearance", "bar-stool-height",
    "bedroom-circulation", "bathroom-vanity-clearance", "crib-clearance",
    "dining-chair-pullout", "laundry-clearance", "closet-aisle", "open-data",
]

def get(url, timeout=45):
    try:
        r = requests.get(url, headers={"User-Agent": UA}, proxies=PROXY, timeout=timeout)
        return r.status_code, r.text
    except Exception as e:
        return None, "ERR:" + str(e)[:80]

def canon(html):
    m = re.search(r'<link[^>]+rel=["\']canonical["\'][^>]*href=["\']([^"\']+)', html, re.I)
    if not m:
        m = re.search(r'<link[^>]+href=["\']([^"\']+)["\'][^>]*rel=["\']canonical["\']', html, re.I)
    return m.group(1) if m else None

def robots_meta(html):
    out = []
    for m in re.finditer(r'<meta[^>]+name=["\']robots["\'][^>]*content=["\']([^"\']+)', html, re.I):
        out.append(m.group(1).lower())
    return out

report = {"mirrors": [], "pages": []}

for m in MIRRORS:
    code, html = get(m)
    rec = {"url": m, "status": code}
    if code == 200:
        c = canon(html)
        rec["canonical"] = c
        rec["self_canonical"] = bool(c) and c.rstrip("/").replace("http://", "https://") == m.rstrip("/").replace("http://", "https://")
        rec["noindex"] = any("noindex" in x for x in robots_meta(html))
        rec["anchors_reewii"] = len(re.findall(r'href=["\']https://reewii\.com/pages/', html))
    else:
        rec["err"] = str(html)[:80]
    report["mirrors"].append(rec)

for p in PAGES:
    u = "https://reewii.com/pages/" + p
    code, html = get(u)
    rec = {"page": p, "status": code}
    if code == 200:
        c = canon(html)
        rec["self_canonical"] = bool(c) and c.rstrip("/").lower() == u.lower()
        rec["noindex"] = any("noindex" in x for x in robots_meta(html))
        rec["has_strip_parent"] = "rw-data-strip" in html
        rec["faq"] = len(re.findall(r'"@type"\s*:\s*"Question"', html))
        rec["words"] = len(re.sub(r"<[^>]+>", " ", html).split())
        t = re.search(r"<title>(.*?)</title>", html, re.S)
        rec["title_len"] = len(t.group(1).strip()) if t else None
    else:
        rec["err"] = str(html)[:80]
    report["pages"].append(rec)

out = os.path.join("dist", "nightly-health.json")
with io.open(out, "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=1)

bad = [x for x in report["mirrors"] if x.get("status") != 200 or not x.get("self_canonical") or x.get("noindex")]
badp = [x for x in report["pages"] if x.get("status") != 200 or not x.get("self_canonical") or x.get("noindex")]
print("mirrors OK:", len([x for x in report['mirrors'] if x.get('status') == 200 and x.get('self_canonical')]), "/", len(MIRRORS))
print("mirror problems:", json.dumps(bad, ensure_ascii=False)[:600])
print("pages OK:", len([x for x in report['pages'] if x.get('status') == 200 and x.get('self_canonical')]), "/", len(PAGES))
print("page problems:", json.dumps(badp, ensure_ascii=False)[:600])
print("strip on sitewide:", len([x for x in report['pages'] if x.get('has_strip_parent')]), "/", len(PAGES))
print("title>60:", [x['page'] for x in report['pages'] if x.get('title_len') and x['title_len'] > 60])
print("words min/max:", min([x['words'] for x in report['pages'] if x.get('words')], default=0), max([x['words'] for x in report['pages'] if x.get('words')], default=0))
