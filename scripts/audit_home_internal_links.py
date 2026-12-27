# -*- coding: utf-8 -*-
"""Read the homepage template + its sections from the theme and count internal links
to /pages/ data pages and /collections/ landing pages."""
import http.client, io, json, os, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def rest(path):
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    C.request("GET", path, headers={"X-Shopify-Access-Token": tok})
    r = C.getresponse()
    return r.status, r.read().decode()


st, body = rest("/admin/api/%s/themes/%s/assets.json?asset[key]=templates/index.json" % (API, THEME))
print("index.json ->", st)
if st != 200:
    print(body[:300]); raise SystemExit
tpl = json.loads(body)["asset"]["value"]
t = json.loads(tpl)
secs = t.get("sections", {})
print("sections:", len(secs))
order = t.get("order") or []
page_links = []
coll_links = []
for sid in order or list(secs):
    s = secs.get(sid, {})
    blob = json.dumps(s, ensure_ascii=False)
    ps = re.findall(r'"?(https://reewii\.com)?/pages/([a-z0-9\-]+)"?', blob)
    cs = re.findall(r'"?(https://reewii\.com)?/collections/([a-z0-9\-]+)"?', blob)
    print("  %-28s type=%-22s pages=%d collections=%d" %
          (sid[:28], s.get("type", "")[:22], len(set(x[1] for x in ps)), len(set(x[1] for x in cs))))
    page_links += [x[1] for x in ps]
    coll_links += [x[1] for x in cs]

print("\n/pages/ links on homepage:", len(set(page_links)), sorted(set(page_links)))
print("/collections/ links on homepage:", len(set(coll_links)), sorted(set(coll_links))[:30])
