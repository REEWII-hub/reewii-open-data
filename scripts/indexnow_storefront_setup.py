# -*- coding: utf-8 -*-
"""Host the IndexNow key as a theme asset on reewii.com (same host, text/plain),
then submit changed URLs to api.indexnow.org with that keyLocation.

  python indexnow_storefront_setup.py            # upload key + print public_url
  python indexnow_storefront_setup.py --submit   # also submit urls
"""
import base64, http.client, io, json, os, ssl, sys, time, urllib.error, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DATA = os.path.join(ROOT, "reewii-open-data")
KEY = io.open(os.path.join(DATA, ".indexnow_key"), encoding="utf-8").read().strip()
KEYNAME = KEY + ".txt"

env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
P = "http://127.0.0.1:7890"
OP = urllib.request.build_opener(urllib.request.ProxyHandler({"http": P, "https": P}))


def rest(method, path, body=None, ctype="application/json"):
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    C.request(method, path, body=body,
              headers={"X-Shopify-Access-Token": tok, "Content-Type": ctype})
    r = C.getresponse()
    return r.status, r.read().decode()


# 1. upload key file as theme asset
payload = json.dumps({"asset": {"key": "assets/" + KEYNAME,
                                "attachment": base64.b64encode((KEY + "\n").encode()).decode()}})
st, body = rest("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), payload.encode())
print("asset put ->", st, body[:160])

st, body = rest("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=assets/%s"
                % (API, THEME, KEYNAME))
if st != 200:
    print("asset read ->", st, body[:200]); sys.exit(1)
asset = json.loads(body)["asset"]
pub = asset.get("public_url")
print("public_url:", pub)

if not pub:
    sys.exit("no public_url on asset")

# 2. confirm the key file is served with the exact key
try:
    with OP.open(urllib.request.Request(pub, headers={"User-Agent": "Mozilla/5.0"}), timeout=45) as r:
        got = r.read().decode().strip()
        ct = r.headers.get("Content-Type")
        code = r.status
    print("verify -> %s %s body_matches=%s" % (code, ct, got == KEY))
    if got != KEY:
        print("body was:", got[:80])
except Exception as e:
    print("verify ERR", type(e).__name__, e)

# 3. submit
if "--submit" in sys.argv:
    urls = json.load(io.open(os.path.join(DATA, "dist", "indexnow-urls.json"), encoding="utf-8"))
    urls = urls[:9000]
    for i in range(0, len(urls), 2000):
        chunk = urls[i:i + 2000]
        pl = {"host": "reewii.com", "key": KEY, "keyLocation": pub, "urlList": chunk}
        req = urllib.request.Request("https://api.indexnow.org/indexnow",
                                     data=json.dumps(pl).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"})
        try:
            with OP.open(req, timeout=90) as r:
                print("indexnow %d urls -> %s %s" % (len(chunk), r.status, r.read().decode()[:100]))
        except urllib.error.HTTPError as e:
            print("indexnow %d urls -> HTTP %s %s" % (len(chunk), e.code, e.read().decode()[:200]))
        except Exception as e:
            print("indexnow ERR", type(e).__name__, e)
        time.sleep(3)
