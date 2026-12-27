# -*- coding: utf-8 -*-
"""Quantify homepage weight: per-section card/collection counts from templates/index.json."""
import http.client, io, json, ssl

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
r = C.getresponse()
raw = r.read().decode()
print("HTTP", r.status, "bytes", len(raw))
tpl = json.loads(json.loads(raw)["asset"]["value"])
sections = tpl.get("sections", {})
order = tpl.get("order") or list(sections.keys())
print("sections:", len(sections), "| order len:", len(order))

rows = []
for sid in order:
    s = sections.get(sid) or {}
    t = s.get("type", "?")
    st = s.get("settings") or {}
    blocks = s.get("blocks") or {}
    colls = []
    def walk(o, path=""):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in ("collection", "collection_1", "collection_2", "collection_3",
                         "collection_4", "collection_5", "collection_6", "collection_7",
                         "collection_8", "collection_list") and isinstance(v, str):
                    colls.append(v)
                walk(v, path + "/" + k)
        elif isinstance(o, list):
            for x in o:
                walk(x, path)
    walk(s)
    limit = st.get("product_limit") or st.get("products_to_show") or st.get("limit") or st.get("count") or ""
    rows.append({
        "id": sid, "type": t, "blocks": len(blocks),
        "colls": len(set(colls)), "limit": limit,
        "keys": sorted(st.keys())[:10],
    })

for x in rows:
    print("%-34s %-32s blocks=%-3s colls=%-3s limit=%s" % (x["id"], x["type"], x["blocks"], x["colls"], x["limit"]))

allc = set()
def walk2(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if isinstance(v, str) and v.startswith("shopify://collections/"):
                allc.add(v.split("/")[-1])
            walk2(v)
    elif isinstance(o, list):
        for x in o:
            walk2(x)
walk2(tpl)
print("unique collection refs:", len(allc))
io.open(ROOT + r"\reewii-open-data\dist\index.json.now", "w", encoding="utf-8").write(json.dumps(tpl, ensure_ascii=False, indent=1))
print("saved dist/index.json.now")
