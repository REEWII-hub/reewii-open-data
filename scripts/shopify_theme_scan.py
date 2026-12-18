import json, os, re, base64, urllib.request, urllib.error, urllib.parse

ENV = {}
for line in open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().lstrip("\ufeff").strip('"').strip("'")] = v.strip().strip('"').strip("'")
print("keys:", list(ENV.keys()))

SHOP = ENV["SHOPIFY_SHOP"]
VER = ENV["SHOPIFY_API_VERSION"]
THEME = ENV["SHOPIFY_THEME_ID"]
CID = ENV["SHOPIFY_CLIENT_ID"]
SEC = ENV["SHOPIFY_CLIENT_SECRET"]
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

def req(method, url, payload=None, headers=None, form=False):
    data = None
    hd = dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    with opener.open(r, timeout=45) as resp:
        return resp.status, resp.read().decode()

# 1. token
st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": CID, "client_secret": SEC, "grant_type": "client_credentials"},
               form=True)
tok = json.loads(body)["access_token"]
print("token ok, len", len(tok))
H = {"X-Shopify-Access-Token": tok}

# 2. list assets
tid = THEME.split("/")[-1]
st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{tid}/assets.json", headers=H)
assets = json.loads(body)["assets"]
keys = [a["key"] for a in assets]
print("assets:", len(keys))
cands = [k for k in keys if re.search(r"(snippets/(meta|schema|head|seo)|layout/theme|sections/.*head)", k, re.I)]
print("liquid/json candidates:", len(cands))

hits = []
for k in cands:
    try:
        st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{tid}/assets.json?asset[key]={urllib.parse.quote(k)}", headers=H)
        if st != 200:
            continue
        val = json.loads(body)["asset"].get("value", "")
        if "sameAs" in val or "legalName" in val:
            n_same = len(re.findall(r"sameAs", val))
            urls = re.findall(r"https://[a-zA-Z0-9./_:-]+", val)
            hits.append((k, n_same, len(val), urls[:25]))
    except Exception as e:
        pass

print("files with sameAs/legalName:", len(hits))
for k, n, ln, urls in hits:
    print(f"\n{k}  sameAs={n}  size={ln}")
    for u in urls:
        if "reewii" in u or "doi" in u or "github" in u or "kaggle" in u or "huggingface" in u or "pypi" in u or "orcid" in u or "zenodo" in u or "figshare" in u:
            print("   ", u)
