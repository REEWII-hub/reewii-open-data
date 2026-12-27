# -*- coding: utf-8 -*-
"""GitHub: releases/tags of reewii-open-data, and whether v1.0.0 vs v2.2.0 differ in file set."""
import json, urllib.request

BASE = "https://api.github.com/repos/REEWII-hub/reewii-open-data"
H = {"User-Agent": "ReeWii-verify/1.0", "Accept": "application/vnd.github+json"}


def get(u):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=40).read())


try:
    tags = get(BASE + "/tags")
    print("tags:", [t["name"] for t in tags])
except Exception as e:
    print("tags err", e)

try:
    rels = get(BASE + "/releases")
    for r in rels:
        print("\nrelease", r["tag_name"], r.get("published_at"), "|", r.get("name"))
        print("  ", " ".join((r.get("body") or "").split())[:500])
except Exception as e:
    print("releases err", e)

try:
    root = get(BASE + "/contents/data")
    print("\ndata/ files:", len(root))
    print(" names:", [f["name"] for f in root][:30])
except Exception as e:
    print("contents err", e)
