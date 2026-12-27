# -*- coding: utf-8 -*-
"""拉 Zenodo 25290889 与 25243604 的元数据（公开 API，无需 token）"""
import json, urllib.request, os

os.environ.setdefault("HTTPS_PROXY", "http://127.0.0.1:7890")
op = urllib.request.build_opener(urllib.request.ProxyHandler(
    {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
      "Accept": "application/json"}

def fetch(rid, use_proxy):
    u = "https://zenodo.org/api/records/%s" % rid
    req = urllib.request.Request(u, headers=UA)
    if use_proxy:
        o = urllib.request.build_opener(urllib.request.ProxyHandler(
            {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}))
        return o.open(req, timeout=40)
    return urllib.request.urlopen(req, timeout=40)

for rid in ["25290889", "25243604"]:
    r = None
    for px in (False, True):
        try:
            r = fetch(rid, px); print("  (proxy=%s ok)" % px); break
        except Exception as e:
            print("  proxy=%s ERR %s" % (px, e))
    if r is None:
        continue
    d = json.loads(r.read().decode())
    md = d.get("metadata", {})
    print("=" * 70)
    print("id", rid, "| version", md.get("version"), "| title:", md.get("title")[:80])
    print("doi", d.get("doi"), "| conceptdoi", d.get("conceptdoi"))
    desc = md.get("description", "")
    print("desc len", len(desc))
    print("has 25243604:", "25243604" in desc, "| has 25243603:", "25243603" in desc,
          "| has superseded:", "superseded" in desc.lower())
    print("TAIL:", desc[-500:].replace("\n", " "))
