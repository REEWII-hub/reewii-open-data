# -*- coding: utf-8 -*-
"""Install the related-collections snippet and hook it into layout/theme.liquid right after the collection FAQ render."""
import io, json, ssl, http.client
ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]; THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def put(key, value):
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME),
              body=json.dumps({"asset": {"key": key, "value": value}}).encode(), headers=H)
    r = C.getresponse(); return r.status, r.read().decode()[:160]


def get(key):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, key), headers=H)
    r = C.getresponse(); raw = r.read().decode()
    return json.loads(raw)["asset"]["value"] if r.status == 200 else None


snippet = io.open(ROOT + r"\reewii-open-data\dist\rw-related-collections-snippet.liquid", encoding="utf-8").read()
print("snippet:", put("snippets/rw-related-collections.liquid", snippet))

layout = get("layout/theme.liquid")
anchor = "    {%- if template.name == 'collection' -%}{%- render 'rw-collection-faq' -%}{%- endif -%}"
if "RW-GEO-RELATED" in layout:
    print("layout already hooked; skipping")
else:
    assert anchor in layout, "anchor line not found"
    block = (anchor + "\n"
             "    {%- comment -%} RW-GEO-RELATED — 集合页横向互链：风格 hub / 同风格换房间 / 同房间换风格；最多 8 条，无候选不输出 {%- endcomment -%}\n"
             "    {%- if template.name == 'collection' -%}{%- render 'rw-related-collections' -%}{%- endif -%}")
    layout = layout.replace(anchor, block, 1)
    io.open(ROOT + r"\reewii-open-data\dist\theme.liquid.new", "w", encoding="utf-8").write(layout)
    print("layout:", put("layout/theme.liquid", layout))

# verify readback
back = get("layout/theme.liquid")
print("hooked:", "RW-GEO-RELATED" in back, "| render present:", "render 'rw-related-collections'" in back)
