# -*- coding: utf-8 -*-
"""Fetch all collection handles + product counts, save to dist/all-handles.json."""
import io, json, ssl, http.client
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok}


def api_get(path):
    C.request("GET", path, headers=H)
    r = C.getresponse(); raw = r.read()
    return r.status, raw


out = []
url = "/admin/api/%s/smart_collections.json?limit=250&fields=id,handle,title,products_count" % API
cstatus, _ = api_get("/admin/api/%s/smart_collections/count.json" % API)
craw = json.loads(_)["count"] if cstatus == 200 else "?"
print("smart collections:", craw)
since = 0
while True:
    st, raw = api_get(url.replace("smart_collections.json", "smart_collections.json")
                      + "&since_id=%d" % since if since else url)
    if st != 200:
        print("ERR", st, raw[:200]); break
    data = json.loads(raw)["smart_collections"]
    if not data: break
    for c in data:
        out.append({"handle": c["handle"], "title": c["title"], "type": "smart", "n": c.get("products_count")})
    since = data[-1]["id"]
print("smart fetched:", len(out))

since = 0
while True:
    p = "/admin/api/%s/custom_collections.json?limit=250&fields=id,handle,title,products_count" % API
    if since: p += "&since_id=%d" % since
    st, raw = api_get(p)
    if st != 200:
        print("ERR custom", st, raw[:200]); break
    data = json.loads(raw)["custom_collections"]
    if not data: break
    for c in data:
        out.append({"handle": c["handle"], "title": c["title"], "type": "custom", "n": c.get("products_count")})
    since = data[-1]["id"]
print("total:", len(out))

io.open(ROOT + r"\reewii-open-data\dist\all-handles.json", "w", encoding="utf-8").write(
    json.dumps(out, ensure_ascii=False, indent=1))

hs = sorted(x["handle"] for x in out)
print("\n--- handles containing style words ---")
for w in ["boho", "japandi", "glam", "traditional", "modern", "fall"]:
    sub = [h for h in hs if h.startswith(w)]
    print("\n[%s] %d: %s" % (w, len(sub), ", ".join(sub)))
