# -*- coding: utf-8 -*-
"""Measure the homepage: internal-link budget by target type, and where the text lives."""
import collections, json, re, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
op = urllib.request.build_opener()
h = op.open(urllib.request.Request("https://reewii.com/?cb=1", headers=UA), timeout=120).read().decode("utf-8", "replace")
print("home chars:", len(h))

# section wrappers
secs = re.findall(r'<section[^>]*?(?:id="([^"]+)")?[^>]*?(?:data-section-type="([^"]*)")?[^>]*>', h)
print("section tags:", h.count("<section"))

# anchors
anchors = re.findall(r'<a\b[^>]*href="([^"]+)"', h)
print("total anchors:", len(anchors))
buckets = collections.Counter()
for a in anchors:
    if a.startswith("#") or a.startswith("mailto"):
        buckets["anchor/mailto"] += 1
    elif a.startswith("/collections/"):
        buckets["collections"] += 1
    elif a.startswith("/products/"):
        buckets["products"] += 1
    elif a.startswith("/pages/"):
        buckets["pages"] += 1
    elif a.startswith("/blogs/"):
        buckets["blogs"] += 1
    elif a.startswith("/"):
        buckets["other-internal"] += 1
    elif "reewii.com" in a:
        buckets["absolute-internal"] += 1
    else:
        buckets["external"] += 1
for k, v in buckets.most_common():
    print("  %-18s %d" % (k, v))

uniq = {k: set() for k in buckets}
for a in anchors:
    if a.startswith("/collections/"):
        uniq["collections"].add(a)
    elif a.startswith("/products/"):
        uniq["products"].add(a)
    elif a.startswith("/pages/"):
        uniq["pages"].add(a)
    elif a.startswith("/blogs/"):
        uniq["blogs"].add(a)
for k, v in uniq.items():
    print("  unique %-12s %d" % (k, len(v)))

body = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", h, flags=re.S)
text = re.sub(r"<[^>]+>", " ", body)
text = re.sub(r"\s+", " ", text)
words = [w for w in re.split(r"\s+", text) if w]
print("visible words (rough):", len(words))

# jsonld ItemList size
blocks = re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', h, re.S)
for b in blocks:
    try:
        d = json.loads(b)
    except Exception:
        continue
    if isinstance(d, dict) and d.get("@type") == "ItemList":
        items = d.get("itemListElement") or []
        print("ItemList entries:", len(items))

# biggest repeated blocks: count product cards
print("product card containers:", len(re.findall(r'class="[^"]*card__heading', h)))
print("collection tiles:", len(re.findall(r'class="[^"]*(?:collection-tile|rw-tile)', h)))
