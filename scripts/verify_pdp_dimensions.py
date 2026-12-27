# -*- coding: utf-8 -*-
import io, json, re, sys, time, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"}
for h in sys.argv[1:]:
    url = "https://reewii.com/products/%s?cb=%d" % (h, int(time.time()))
    html = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read().decode("utf-8", "replace")
    blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S)
    hit = None
    for b in blocks:
        try:
            d = json.loads(b)
        except Exception:
            continue
        for o in (d if isinstance(d, list) else [d]):
            if isinstance(o, dict) and o.get("@type") == "Product":
                hit = o
    if not hit:
        print("%-50s NO Product JSON-LD (%d blocks)" % (h[:50], len(blocks)))
        continue
    def q(k):
        v = hit.get(k)
        return "%s%s" % (v.get("value"), v.get("unitCode")) if isinstance(v, dict) else "-"
    print("%-50s width=%-8s depth=%-8s height=%-8s valid=%s" % (
        h[:50], q("width"), q("depth"), q("height"), json.dumps(hit)[:0] == ""))
    print("    dims-string:", json.dumps([p.get("value") for p in (hit.get("additionalProperty") or []) if p.get("name") == "Dimensions"], ensure_ascii=False))
