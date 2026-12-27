# -*- coding: utf-8 -*-
"""探针：本轮开工前先摸清三件事
1) 当前 App 的授权 scope（能不能 publishableUnpublish 集合）
2) 5 对重复集合的旧 URL 现在是否仍是 200
3) API 版本与集合 published 状态
"""
import json
import os
import sys
import urllib.request

sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\scripts")
from _shop_api import gql, SHOP, VER  # noqa: E402

print("shop=%s ver=%s" % (SHOP, VER))

q = '''{ currentAppInstallation { accessScopes { handle } } }'''
try:
    scopes = [s["handle"] for s in gql(q)["currentAppInstallation"]["accessScopes"]]
    print("scopes(%d): %s" % (len(scopes), ", ".join(sorted(scopes))))
except Exception as e:
    print("scopes FAIL:", e)

HANDLES = [
    "seasonal-and-holiday-d-cor", "seasonal-and-holiday-holiday-decor",
    "shoe-racks-and-cabinets", "storage-shoe-storage",
    "japandi-home-office-desks", "traditional-home-office-furniture",
    "clothes-racks", "garment-racks",
    "new-year-2027", "thanksgiving-decor",
    "bath-and-laundry-bathroom-storage", "bath-accessories-cat2",
]
q2 = '''query($q:String!){ collections(first:20, query:$q) { nodes { handle title
  productsCount { count } resourcePublications(first:5){ nodes { isPublished } } } } }'''
for h in HANDLES:
    try:
        d = gql(q2, {"q": "handle:%s" % h})["collections"]["nodes"]
        if not d:
            print("%-42s NOT FOUND" % h)
            continue
        n = d[0]
        pubs = [p["isPublished"] for p in n["resourcePublications"]["nodes"]]
        print("%-42s products=%-5s published=%s title=%s" % (
            h, n["productsCount"]["count"], pubs, n["title"][:40]))
    except Exception as e:
        print("%-42s ERR %s" % (h, str(e)[:80]))

print("\n--- live status (storefront, no proxy) ---")
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


op_nr = urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect)
for h in HANDLES:
    u = "https://reewii.com/collections/%s" % h
    try:
        r = op_nr.open(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30)
        print("%-42s %s" % (h, r.status))
    except urllib.error.HTTPError as e:
        loc = e.headers.get("Location", "")
        print("%-42s %s -> %s" % (h, e.code, loc[:70]))
    except Exception as e:
        print("%-42s ERR %s" % (h, str(e)[:60]))
