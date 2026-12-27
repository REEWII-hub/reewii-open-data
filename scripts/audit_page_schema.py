# -*- coding: utf-8 -*-
"""Check the 25 data pages for extractable structured data (FAQPage/Dataset/Article) and answer length."""
import json, re, ssl, sys, urllib.request

P = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
OP = urllib.request.build_opener(urllib.request.ProxyHandler(P), urllib.request.HTTPSHandler(context=ctx))

SLUGS = ("furniture-clearance-dimensions mattress-sizes sofa-sizes dining-table-sizes closet-depth-sizes "
         "rug-sizes coffee-table-sizes tv-size-viewing-distance kitchen-island-aisle-width desk-chair-clearance "
         "bookshelf-depth-sizes curtain-rod-length dresser-clearance nightstand-height sideboard-depth "
         "wall-art-hanging-height doorway-stair-clearance bar-stool-height bedroom-circulation "
         "bathroom-vanity-clearance crib-clearance dining-chair-pullout laundry-clearance closet-aisle open-data").split()
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131 Safari/537.36"}

rows = []
for slug in SLUGS:
    url = "https://reewii.com/pages/%s" % slug
    try:
        html = OP.open(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "ignore")
    except Exception as ex:
        rows.append({"slug": slug, "error": type(ex).__name__}); print(slug, "ERR", type(ex).__name__, flush=True); continue
    types = sorted(set(re.findall(r'"@type"\s*:\s*"([A-Za-z]+)"', html)))
    # main copy block: rte or page content
    m = re.search(r'<div class="[^"]*rte[^"]*"[^>]*>(.*?)</div>\s*</div>', html, re.S)
    text = re.sub(r"<[^>]+>", " ", m.group(1)) if m else ""
    text = re.sub(r"\s+", " ", text).strip()
    rows.append({"slug": slug, "bytes": len(html), "jsonld_types": types, "body_words": len(text.split()),
                 "faq_q": html.count("Question") if "FAQPage" in html else 0})

print("%-32s %8s %5s %s" % ("slug", "bytes", "words", "jsonld"))
for r in rows:
    if "error" in r:
        print("%-32s ERR %s" % (r["slug"], r["error"])); continue
    print("%-32s %8d %5d %s" % (r["slug"], r["bytes"], r["body_words"], ",".join(r["jsonld_types"])))
json.dump(rows, open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\page-schema-audit.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
