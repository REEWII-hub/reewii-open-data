# -*- coding: utf-8 -*-
import io, json, re, sys, time, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122 Safari/537.36"}
url = "https://reewii.com/?cb=%d" % int(time.time())
html = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read().decode("utf-8", "replace")
blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S)
print("JSON-LD blocks:", len(blocks))
objs = []
for i, b in enumerate(blocks):
    try:
        d = json.loads(b)
        objs.append(d)
        print("  block %d ok  @type=%s" % (i, d.get("@type") if isinstance(d, dict) else "list"))
    except Exception as e:
        print("  block %d PARSE FAIL: %s" % (i, str(e)[:120]))
        print("    head:", b.strip()[:160].replace("\n", " "))
for d in objs:
    if isinstance(d, dict) and d.get("@type") == "Organization":
        print("\nOrganization.sameAs 条数:", len(d.get("sameAs") or []))
        for s in (d.get("sameAs") or []):
            print("   ", s)
    if isinstance(d, dict) and d.get("@graph"):
        for g in d["@graph"]:
            if g.get("@type") == "WebPage":
                print("\nWebPage.sameAs 条数:", len(g.get("sameAs") or []))
                a = g.get("author") or {}
                print("author.sameAs 条数:", len(a.get("sameAs") or []))
                print("WebPage 其他字段:", [k for k in g if k not in ("sameAs", "author")])
