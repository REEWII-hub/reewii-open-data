# -*- coding: utf-8 -*-
"""How many distinct collections does the homepage link, and how many blocks does the
heaviest section carry? (for a weight-reduction proposal)"""
import io, json, os, re, http.client, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
h = io.open(os.path.join(DIST, "home-live.html"), encoding="utf-8").read()
handles = re.findall(r'href="/collections/([a-z0-9\-]+)"', h)
print("collection links:", len(handles), "distinct:", len(set(handles)))
print("top repeated:", sorted(((handles.count(x), x) for x in set(handles)), reverse=True)[:10])

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
C.set_tunnel(SHOP, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME),
          headers={"X-Shopify-Access-Token": TOK})
tpl = json.loads(json.loads(C.getresponse().read().decode())["asset"]["value"])

for sid in ("promotional_collections_yuKzog", "featcol_6va5Te", "featured_collections_hKFfTF",
            "collist_showcase_m1cOUN"):
    s = tpl["sections"].get(sid) or {}
    blocks = s.get("blocks") or {}
    print("\n%s type=%s blocks=%d" % (sid, s.get("type"), len(blocks)))
    keys = {k: v for k, v in (s.get("settings") or {}).items()
            if k.startswith(("columns", "rows", "limit", "products", "count", "grid", "item"))}
    print("   count-ish settings:", json.dumps(keys, ensure_ascii=False)[:300])
    if blocks:
        types = {}
        for bl in blocks.values():
            types[bl.get("type")] = types.get(bl.get("type"), 0) + 1
        print("   block types:", types)
