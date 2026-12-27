# -*- coding: utf-8 -*-
"""Verify live: homepage ItemList, llms.txt DOI, no liquid errors, page size delta."""
import json, re, time, urllib.request
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def get(u):
    req = urllib.request.Request(u + ("&" if "?" in u else "?") + "cb=%d" % time.time(),
                                 headers={"User-Agent": UA})
    r = urllib.request.urlopen(req, timeout=90)
    return r.read().decode("utf-8", "ignore")


h = get("https://reewii.com/")
print("home chars:", len(h), "| liquid errors:", len(re.findall("Liquid error", h)))
blocks = re.findall(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', h, re.S)
ok = 0
for b in blocks:
    try:
        d = json.loads(b)
        ok += 1
    except Exception as e:
        print("  JSON FAIL:", e, b[:120])
        continue
    t = d.get("@type") if isinstance(d, dict) else None
    if t == "ItemList":
        print("  ItemList ok: numberOfItems =", d.get("numberOfItems"))
        for it in d["itemListElement"]:
            print("    %2d %-38s %s" % (it["position"], it["name"][:38], it["url"].replace("https://reewii.com", "")))
print("  ld blocks:", len(blocks), "| parsed ok:", ok)

ll = get("https://reewii.com/llms.txt")
print("llms.txt chars:", len(ll))
for kw in ["10.5281/zenodo.25290889", "10.5281/zenodo.25243603", "10.7910/DVN/QESCI5", "Cite as", "16 tables only"]:
    print("   %-26s %s" % (kw, kw in ll))
m = re.search(r"Cite as:.{0,200}", ll)
print("   line:", m.group(0)[:200] if m else "NONE")
