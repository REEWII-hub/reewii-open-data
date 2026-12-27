# -*- coding: utf-8 -*-
"""把 room-tours hub 的 CTA browse_link 从 404 的 /pages/interior-design-service 改成 /pages/contact。"""
import io, json, re, sys, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
TPL = "templates/page.room-tours.json"
OLD, NEW = "/pages/interior-design-service", "/pages/contact"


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


Q = """query($id:ID!,$f:[String!]!){ theme(id:$id){ files(filenames:$f){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }"""
raw = gql(Q, {"id": E["SHOPIFY_THEME_ID"], "f": [TPL]})["theme"]["files"]["nodes"][0]["body"]["content"]
print("live chars:", len(raw), "| OLD 出现:", raw.count(OLD))
if OLD not in raw:
    print("已无旧链接，无需处理")
    raise SystemExit(0)
new = raw.replace(OLD, NEW)
json.loads(re.sub(r"^\s*/\*.*?\*/", "", new, flags=re.S))  # 语法自检
print("NEW 出现:", new.count(NEW))
if "--apply" not in sys.argv:
    print("[dry-run] 加 --apply 写入")
    raise SystemExit(0)
M = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$themeId, files:$files){ upsertedThemeFiles{ filename } userErrors{ filename message } }
}"""
r = gql(M, {"themeId": E["SHOPIFY_THEME_ID"],
            "files": [{"filename": TPL, "body": {"type": "TEXT", "value": new}}]})["themeFilesUpsert"]
print("userErrors:", r["userErrors"])
chk = gql(Q, {"id": E["SHOPIFY_THEME_ID"], "f": [TPL]})["theme"]["files"]["nodes"][0]["body"]["content"]
print("回读 OLD:", chk.count(OLD), "NEW:", chk.count(NEW))
