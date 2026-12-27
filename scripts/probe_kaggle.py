# -*- coding: utf-8 -*-
"""Probe the Kaggle dataset: current description, table count, whether it carries the DOI."""
import io, json, os, re, sys, urllib.request

KJ = os.path.join(os.environ["USERPROFILE"], ".kaggle", "kaggle.json")
c = json.load(io.open(KJ, encoding="utf-8"))
u, k = c.get("username"), c.get("key")
print("kaggle user:", u)

SLUG = "reewiishop/reewii-open-data"
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
import base64
auth = base64.b64encode(("%s:%s" % (u, k)).encode()).decode()
op.addheaders = [("Authorization", "Basic " + auth), ("User-Agent", "reewii-agent")]

for path in ["/api/v1/datasets/view/" + SLUG]:
    try:
        r = op.open(urllib.request.Request("https://www.kaggle.com" + path), timeout=45)
        d = json.loads(r.read())
        print("HTTP", r.status)
        for key in ("title", "subtitle", "versionNumber", "lastUpdated", "isPrivate", "licenseName", "totalBytes"):
            print("  %-13s %s" % (key, d.get(key)))
        files = d.get("files", [])
        print("  files:", len(files))
        for f in files[:30]:
            print("    ", f.get("name"), f.get("totalBytes"))
        desc = d.get("description") or ""
        print("  description chars:", len(desc))
        print("  has 25243603:", "25243603" in desc, "| has 'Cite as':", "Cite as" in desc)
        print("  desc head:", desc[:300].replace("\n", " / "))
        io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\kaggle_meta.json", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
    except Exception as e:
        print(path, "FAIL", type(e).__name__, e)
