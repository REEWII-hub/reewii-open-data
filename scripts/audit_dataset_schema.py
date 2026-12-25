# -*- coding: utf-8 -*-
"""审计 28 个数据页的 JSON-LD：Dataset 记录字段完整性（GEO / Google Dataset Search 资格）。

检查每个页面里 type=Dataset 的节点是否具备：
  name / description / url / identifier / license / creator / publisher /
  distribution 或 contentUrl / version / datePublished 或 dateModified /
  isAccessibleForFree / citation 或 sameAs
输出 dist/dataset_schema_audit.json 与控制台表格。
"""
import json
import os
import re
import urllib.request

BASE = "https://reewii.com"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "dist", "dataset_schema_audit.json")

PAGES = ["open-data", "cite-reewii-open-data", "open-data-changelog"]
TABLES = """bar-stool-height bathroom-vanity-clearance bedroom-circulation bookshelf-depth-sizes
closet-aisle closet-depth-sizes coffee-table-sizes crib-clearance curtain-rod-length
desk-chair-clearance dining-chair-pullout dining-table-sizes doorway-stair-clearance
dresser-clearance furniture-clearance-dimensions kitchen-island-aisle-width laundry-clearance
lighting-placement mattress-sizes nightstand-height rug-sizes sideboard-depth sofa-sizes
tv-size-viewing-distance wall-art-hanging-height""".split()
PAGES += TABLES

REQUIRED = ["name", "description", "license", "creator", "version", "datePublished"]
NICE = ["identifier", "publisher", "distribution", "isAccessibleForFree", "citation",
        "temporalCoverage", "spatialCoverage", "keywords", "variableMeasured"]


def fetch(url):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept-Language": "en-US,en;q=0.9",
    })
    with opener.open(req, timeout=45) as r:
        return r.read().decode("utf-8", "replace")


def jsonld_blocks(html):
    out = []
    for m in re.finditer(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
                         html, re.S | re.I):
        raw = m.group(1).strip()
        try:
            out.append(json.loads(raw))
        except Exception:
            out.append({"_parse_error": raw[:200]})
    return out


def walk(node, acc):
    if isinstance(node, dict):
        t = node.get("@type")
        types = t if isinstance(t, list) else [t]
        if any(x and "Dataset" in str(x) for x in types):
            acc.append(node)
        for v in node.values():
            walk(v, acc)
    elif isinstance(node, list):
        for v in node:
            walk(v, acc)
    return acc


rows = []
for p in PAGES:
    url = "%s/pages/%s" % (BASE, p)
    try:
        html = fetch(url)
    except Exception as e:
        rows.append({"handle": p, "error": str(e)})
        print("%-34s FETCH ERROR %s" % (p, e))
        continue
    blocks = jsonld_blocks(html)
    ds = walk(blocks, [])
    if not ds:
        rows.append({"handle": p, "error": "no Dataset node", "jsonld_blocks": len(blocks)})
        print("%-34s NO DATASET NODE (blocks=%d)" % (p, len(blocks)))
        continue
    # 取信息最全的那一个
    best = max(ds, key=lambda d: len([k for k in REQUIRED + NICE if k in d]))
    missing_req = [k for k in REQUIRED if k not in best]
    missing_nice = [k for k in NICE if k not in best]
    ver = best.get("version")
    rows.append({"handle": p, "dataset_nodes": len(ds), "missing_required": missing_req,
                 "missing_recommended": missing_nice, "version": ver,
                 "license": (best.get("license") or "")[:80] if isinstance(best.get("license"), str) else best.get("license"),
                 "datePublished": best.get("datePublished"), "dateModified": best.get("dateModified"),
                 "has_distribution": "distribution" in best})
    flag = "OK" if not missing_req else "MISS"
    print("%-34s %s  nodes=%d v=%s req_missing=%s nice_missing=%s"
          % (p, flag, len(ds), ver, ",".join(missing_req) or "-", ",".join(missing_nice) or "-"))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"pages": rows}, f, ensure_ascii=False, indent=2)
print("\nwrote", OUT)

bad = [r for r in rows if r.get("missing_required") or r.get("error")]
print("page count=%d  problem=%d" % (len(rows), len(bad)))
