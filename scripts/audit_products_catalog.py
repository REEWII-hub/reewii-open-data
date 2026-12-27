#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Measure the reewii.com product catalog: how thin and how duplicated it is."""
import json
import os
import re
import ssl
import urllib.parse
import urllib.request
from collections import Counter

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "dist", "product-audit.json")


def load_env(path):
    d = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def opener():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    h = urllib.request.ProxyHandler({"http": PROXY, "https": PROXY})
    return urllib.request.build_opener(h, urllib.request.HTTPSHandler(context=ctx))


env = load_env(ENV)
shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
op = opener()
body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
req = urllib.request.Request("https://%s/admin/oauth/access_token" % shop, data=body,
                             headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(op.open(req, timeout=60).read())["access_token"]


def call(path):
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    r = urllib.request.Request(url, headers={"X-Shopify-Access-Token": tok})
    with op.open(r, timeout=120) as resp:
        return resp


rows = []
url = "products.json?limit=250&fields=id,handle,title,body_html,published_at,product_type,vendor"
while url:
    resp = call(url)
    batch = json.loads(resp.read().decode())["products"]
    rows.extend(batch)
    link = resp.headers.get("Link", "")
    nxt = re.search(r'<([^>]+)>;\s*rel="next"', link)
    url = nxt.group(1).split("/admin/api/")[-1] if nxt else None
    print("fetched", len(rows))

words = []
recs = []
for p in rows:
    txt = re.sub(r"<[^>]+>", " ", p.get("body_html") or "")
    w = len(re.findall(r"[A-Za-z0-9']+", txt))
    words.append(w)
    recs.append({"handle": p["handle"], "title": p["title"], "words": w,
                 "type": p.get("product_type", ""), "published": bool(p.get("published_at"))})

words.sort()
n = len(words)


def pct(p):
    return words[min(n - 1, int(n * p))] if n else 0


print("\nproducts:", n)
print("description words: min=%d p25=%d median=%d p75=%d max=%d" % (words[0], pct(.25), pct(.5), pct(.75), words[-1]))
print("empty (<20 words):", sum(1 for w in words if w < 20))
print("thin (<60 words):", sum(1 for w in words if w < 60))
print("ok (>=150 words):", sum(1 for w in words if w >= 150))

titles = Counter(r["title"] for r in recs)
dupes = {t: c for t, c in titles.items() if c > 1}
print("duplicate titles:", len(dupes), "covering", sum(dupes.values()), "products")
for t, c in list(dupes.items())[:5]:
    print("   x%d %s" % (c, t[:80]))

types = Counter(r["type"] for r in recs)
print("product_type buckets:", len(types))
for t, c in types.most_common(8):
    print("   %-34s %d" % (t[:34] or "(blank)", c))

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as fh:
    json.dump({"count": n, "words": words, "products": recs}, fh, ensure_ascii=False, indent=1)
print("saved", OUT)
