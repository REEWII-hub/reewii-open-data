# -*- coding: utf-8 -*-
"""Submit each self-controlled mirror homepage to IndexNow (Bing/Seznam/Yandex).
Key file must live at the host root (or mirror prefix for github.io).
Run: python scripts/indexnow_mirrors.py
"""
import json, os, sys, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = open(os.path.join(ROOT, ".indexnow_key"), encoding="utf-8").read().strip()
P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))

HOSTS = [
    "reewii-open-data-explorer.netlify.app",
    "reewii-open-data-explorer.vercel.app",
    "reewii-open-data.neocities.org",
    "reewii-reewii-open-data-explorer.static.hf.space",
    "reewii-open-data.onrender.com",
    "reewii-open-data.pages.dev",
    "reewii-hub.github.io",
]

for host in HOSTS:
    prefix = "/reewii-open-data" if host.endswith("github.io") else ""
    kl = "https://%s%s/%s.txt" % (host, prefix, KEY)
    try:
        with OP.open(urllib.request.Request(kl, headers={"User-Agent": "Mozilla/5.0"}), timeout=45) as r:
            body = r.read().decode().strip()
            code = r.status
    except Exception as e:
        print("%-52s keyfile ERR %s" % (host, type(e).__name__))
        continue
    if body != KEY:
        print("%-52s keyfile %s mismatch -> skip" % (host, code))
        continue
    urls = ["https://%s%s/" % (host, prefix), "https://%s%s/llms.txt" % (host, prefix)]
    payload = {"host": host, "key": KEY, "keyLocation": kl, "urlList": urls}
    req = urllib.request.Request(
        "https://api.indexnow.org/indexnow",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    try:
        with OP.open(req, timeout=60) as r:
            print("%-52s keyfile %s  indexnow -> %s (%d urls)" % (host, code, r.status, len(urls)))
    except urllib.error.HTTPError as e:
        print("%-52s keyfile %s  indexnow -> HTTP %s %s" % (host, code, e.code, e.read().decode()[:120]))
    except Exception as e:
        print("%-52s keyfile %s  indexnow ERR %s" % (host, code, type(e).__name__))
    time.sleep(2)
