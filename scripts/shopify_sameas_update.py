import json, os, re, urllib.request, urllib.parse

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
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))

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
    with opener.open(r, timeout=60) as resp:
        return resp.status, resp.read().decode()

st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]=sections%2Fheader.liquid", headers=H)
val = json.loads(body)["asset"]["value"]

bak_dir = os.path.join(ROOT, "dist", "shopify-backup")
os.makedirs(bak_dir, exist_ok=True)
bak = os.path.join(bak_dir, "header.liquid.bak")
if not os.path.exists(bak):
    open(bak, "w", encoding="utf-8", newline="").write(val)
print("backup:", bak, os.path.getsize(bak), "bytes")

start = val.index("{%- assign rw_org_social")
end = val.index("%}", start)
statement = val[start:end]
print("---- current statement ----")
print(statement[-700:])

additions = [
    "https://reewii-hub.github.io/reewii-open-data",
    "https://huggingface.co/spaces/reewii/reewii-open-data-explorer",
    "https://orcid.org/0009-0004-3133-1723",
    "https://gist.github.com/REEWII-hub/be79e1cd5b55e33b72f3ee7a44364345",
    "https://www.f6s.com/reewii",
]
new_bits = "".join(u for u in additions if u not in statement)
add_str = "".join("|" + u for u in additions if u not in statement)
print("---- adding ----")
print([u for u in additions if u not in statement])

if not add_str:
    print("nothing to add")
else:
    # append inside the trailing string literal: ...open-data/' -%}
    insert_at = start + statement.rindex("'")
    new_val = val[:insert_at] + add_str + val[insert_at:]
    assert len(new_val) == len(val) + len(add_str)
    st, r = req("PUT", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json", {"asset": {"key": "sections/header.liquid", "value": new_val}}, headers=H)
    print("put:", st, (json.loads(r).get("asset", {}).get("updated_at") if st == 200 else r[:300]))
