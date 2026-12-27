# -*- coding: utf-8 -*-
"""把本次改动的主站 URL 提交 IndexNow（reewii.com 自身 host）。"""
import json
import os
import urllib.request

for k in ("HTTPS_PROXY", "HTTP_PROXY", "https_proxy", "http_proxy"):
    os.environ.pop(k, None)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()
UA = {"User-Agent": "Mozilla/5.0"}

keyurl = "https://reewii.com/%s.txt" % KEY
try:
    body = urllib.request.urlopen(urllib.request.Request(keyurl, headers=UA), timeout=45).read().decode().strip()
    print("key file at reewii.com:", body == KEY, "->", keyurl)
except Exception as e:
    print("key file ERR", str(e)[:60])
    raise SystemExit(1)

PAGES = [
    "cite-reewii-open-data", "open-data-changelog", "open-data",
    "bar-stool-height", "bathroom-vanity-clearance", "bedroom-circulation", "bookshelf-depth-sizes",
    "closet-aisle", "closet-depth-sizes", "coffee-table-sizes", "crib-clearance", "curtain-rod-length",
    "desk-chair-clearance", "dining-chair-pullout", "dining-table-sizes", "doorway-stair-clearance",
    "dresser-clearance", "furniture-clearance-dimensions", "kitchen-island-aisle-width",
    "laundry-clearance", "lighting-placement", "mattress-sizes", "nightstand-height", "rug-sizes",
    "sideboard-depth", "sofa-sizes", "tv-size-viewing-distance", "wall-art-hanging-height",
]
urls = ["https://reewii.com/pages/%s" % h for h in PAGES] + [
    "https://reewii.com/llms.txt", "https://reewii.com/agents.md", "https://reewii.com/sitemap.xml"]
payload = {"host": "reewii.com", "key": KEY, "keyLocation": keyurl, "urlList": urls}
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                             headers={"Content-Type": "application/json; charset=utf-8",
                                      "User-Agent": "Mozilla/5.0"})
with urllib.request.urlopen(req, timeout=60) as r:
    print("indexnow reewii.com:", r.status, "urls:", len(urls))
