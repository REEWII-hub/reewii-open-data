# -*- coding: utf-8 -*-
"""检查内容页模板里 rw_style_faq 的挂载情况（含 room-tours hub）。"""
import io, json, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
FILES = ["templates/page.room-tours.json", "templates/page.inspiration.json",
         "templates/page.inspiration-living-room.json", "templates/page.inspiration-bedroom.json",
         "templates/page.inspiration-dining-room.json", "templates/page.inspiration-outdoor.json",
         "templates/page.inspiration-home-office.json", "templates/page.shop-by-style.json"]


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
        "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    out = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in out:
        raise SystemExit(json.dumps(out["errors"], ensure_ascii=False)[:400])
    return out["data"]


Q = """query($id:ID!, $f:[String!]!){
  theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } }
}"""
res = gql(Q, {"id": E["SHOPIFY_THEME_ID"], "f": FILES})["theme"]["files"]["nodes"]
print("returned:", len(res))
for n in res:
    c = n["body"]["content"]
    clean = re.sub(r"^\s*/\*.*?\*/", "", c, flags=re.S)
    j = json.loads(clean)
    order = j.get("order") or []
    sec = (j.get("sections") or {}).get("rw_style_faq") or {}
    print("%-46s %6d chars  faq=%s type=%s" % (n["filename"], len(c), "rw_style_faq" in order, sec.get("type")))
