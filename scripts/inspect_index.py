# -*- coding: utf-8 -*-
"""Dump templates/index.json structure: per-section weight, block counts,
collection references and duplicate handles."""
import http.client, io, json, os, ssl, re, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}

C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME), headers=H)
raw = C.getresponse().read().decode()
J = json.loads(json.loads(raw)["asset"]["value"])
io.open(ROOT + r"\reewii-open-data\dist\index.json.now", "w",
        encoding="utf-8").write(json.dumps(J, ensure_ascii=False, indent=1))

print("total sections:", len(J["sections"]), " order:", len(J["order"]))
print("\n%-46s %-28s %9s %7s" % ("section key", "type", "bytes", "blocks"))
rows = []
refs = []
HANDLE = re.compile(r"shopify://collections/([a-z0-9\-]+)")
for k in J["order"]:
    s = J["sections"].get(k)
    if not s:
        print("MISSING in sections:", k); continue
    sz = len(json.dumps(s, ensure_ascii=False).encode())
    nb = len(s.get("blocks") or {})
    rows.append((sz, k, s.get("type"), nb))
    refs += HANDLE.findall(json.dumps(s, ensure_ascii=False))
for sz, k, t, nb in sorted(rows, reverse=True)[:16]:
    print("%-46s %-28s %9d %7d" % (k, t, sz, nb))

print("\ncollection refs total:", len(refs), " unique:", len(set(refs)))
dup = {h: n for h, n in collections.Counter(refs).items() if n > 1}
print("handles referenced more than once:", len(dup))
print("top dups:", sorted(dup.items(), key=lambda x: -x[1])[:10])

big = J["sections"].get("promotional_collections_yuKzog")
if big:
    bl = big.get("blocks") or {}
    print("\npromotional_collections_yuKzog blocks:", len(bl))
    kinds = collections.Counter(v.get("type") for v in bl.values())
    print("block types:", dict(kinds))
    inner = [h for v in bl.values() for h in HANDLE.findall(json.dumps(v, ensure_ascii=False))]
    print("refs inside:", len(inner), "unique:", len(set(inner)))
    print("settings keys:", list((big.get("settings") or {}).keys()))
