# -*- coding: utf-8 -*-
"""打印 /pages/open-data 的 h2/h3 与关键 class，找插链位置"""
import io, json, re, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"]; VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


body = gql("""query{ pages(first:3, query:"handle:open-data"){ nodes{ handle body } } }""")["data"]["pages"]["nodes"][0]["body"]
io.open(BASE + r"\dist\open_data_live_2026-12-20.html", "w", encoding="utf-8").write(body)
print("len", len(body))
for m in re.finditer(r"<h([1-4])[^>]*>(.*?)</h\1>", body, re.S):
    txt = re.sub(r"<[^>]+>", "", m.group(2)).strip()
    print("H%s @%d  %s" % (m.group(1), m.start(), txt[:80]))
print("--- classes ---")
print(sorted(set(re.findall(r'class="([a-z0-9\- _]+)"', body)))[:40])
