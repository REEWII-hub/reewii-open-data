# -*- coding: utf-8 -*-
"""Survey: llms.txt contents, all pages with body sizes, and where Organization schema lives."""
import io, json, re, ssl, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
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


# 1) llms.txt
ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36"
txt = urllib.request.urlopen(urllib.request.Request("https://reewii.com/llms.txt", headers={"User-Agent": UA}),
                             timeout=30, context=ctx).read().decode("utf-8", "ignore")
io.open(BASE + r"\dist\llms_txt_live.txt", "w", encoding="utf-8").write(txt)
urls = sorted(set(re.findall(r"https?://[^\s\)\]\"'<>]+", txt)))
io.open(BASE + r"\dist\llms_external_urls.json", "w", encoding="utf-8").write(json.dumps(urls, indent=1))
print("llms.txt:", len(txt), "chars;", len(urls), "urls")
for u in urls:
    if "reewii.com" not in u:
        print("   EXT", u)

# 2) pages
Q = """query($c:String){ pages(first:100, after:$c){ pageInfo{hasNextPage endCursor}
 nodes{ id handle title templateSuffix body } } }"""
cur, pages = None, []
while True:
    r = gql(Q, {"c": cur})["data"]["pages"]
    pages += r["nodes"]
    if not r["pageInfo"]["hasNextPage"]:
        break
    cur = r["pageInfo"]["endCursor"]
rows = [{"id": p["id"], "handle": p["handle"], "title": p["title"],
         "tpl": p["templateSuffix"] or "", "body_len": len(p["body"] or "")} for p in pages]
rows.sort(key=lambda x: -x["body_len"])
print("\npages:", len(rows))
for r_ in rows[:40]:
    print("  %6d  %-42s %-28s %s" % (r_["body_len"], r_["handle"][:42], r_["tpl"][:28], r_["title"][:40]))
io.open(BASE + r"\dist\pages_index.json", "w", encoding="utf-8").write(json.dumps(rows, ensure_ascii=False, indent=1))
