# -*- utf-8 -*-
"""验证精简 page.json 后 6 个页面的实际内容：样板串味已消失、原内容与 FAQ schema 仍在。"""
import json, re, urllib.request

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))

def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36",
        "Cache-Control": "no-cache"})
    return opener.open(req, timeout=120).read().decode("utf-8", "replace")

PAGES = [
    ("cite-reewii-open-data", ["APA 7", "MLA", "Chicago", "BibTeX", "CC BY 4.0"]),
    ("lighting-placement", ["FAQPage", "Lumens" ]),
    ("apartment-furniture-clearance-chart", ["FAQPage"]),
    ("ada-vs-design-guideline-clearance", ["FAQPage", "ADA"]),
    ("size-guide", ["size"]),
    ("open-data-changelog", ["v2.4.0"]),
]
BOILER = ["Living Room Ideas", "How to Furnish Your Living Room", "Furnish Your Living Room"]

res = []
for handle, musts in PAGES:
    url = "https://reewii.com/pages/%s?vc=%d" % (handle, 20261226)
    try:
        h = get(url)
    except Exception as e:
        res.append({"handle": handle, "error": str(e)})
        continue
    txt = re.sub(r"<[^>]+>", " ", h)
    txt = re.sub(r"\s+", " ", txt)
    boiler_hits = {b: (b.lower() in txt.lower()) for b in BOILER}
    must_hits = {m: (m.lower() in txt.lower()) for m in musts}
    res.append({
        "handle": handle, "bytes": len(h), "text_len": len(txt),
        "boiler": boiler_hits, "musts": must_hits,
        "ok": (not any(boiler_hits.values())) and all(must_hits.values()),
    })

json.dump(res, open("dist/page_slim_verify.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for r in res:
    if "error" in r:
        print("ERR ", r["handle"], r["error"])
        continue
    print("%-38s ok=%s boiler=%s musts=%s" % (
        r["handle"], r["ok"],
        [k for k, v in r["boiler"].items() if v] or "none",
        [k for k, v in r["musts"].items() if not v] or "all present"))
