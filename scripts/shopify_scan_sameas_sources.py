import json, os, urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV = {}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")

SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
TID = ENV["SHOPIFY_THEME_ID"].split("/")[-1]
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with op.open(r, timeout=120) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json", headers=H)
assets = json.loads(body)["assets"]
print("total assets:", len(assets))
hit = []
for a in assets:
    key = a["key"]
    if not key.endswith(".liquid"):
        continue
    try:
        st, b2 = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset%5Bkey%5D=" + urllib.parse.quote(key), headers=H)
        v = json.loads(b2).get("asset", {}).get("value", "")
    except Exception as e:
        print("ERR", key, e)
        continue
    marks = []
    if "f6s.com/reewii" in v:
        marks.append("f6s")
    if "netlify.app" in v:
        marks.append("netlify")
    if "gist.github.com/REEWII-hub" in v:
        marks.append("gist")
    if marks:
        hit.append((key, marks, len(v)))
for h in hit:
    print(" ", h)
