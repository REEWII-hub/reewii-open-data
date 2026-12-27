# -*- coding: utf-8 -*-
"""Pull templates/agents.md.liquid + the cite page body, save to dist for patching."""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP = E["SHOPIFY_SHOP"]
VER = E.get("SHOPIFY_API_VERSION", "2026-10")


def token():
    body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
            "grant_type": "client_credentials"}
    req = urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP,
                                 data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=40).read())["access_token"]


TOK = token()


def gql(q, v=None):
    body = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=body,
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


q = """
query($id: ID!) {
  theme(id: $id) { files(filenames: ["templates/agents.md.liquid"]) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } }
  page(id: $id) { id title handle body }
}
"""
r = gql(q, {"id": E["SHOPIFY_THEME_ID"], "id2": ""})["data"]
md = r["theme"]["files"]["nodes"][0]["body"]["content"]
io.open(os.path.join(DIST, "agents_live_before_doi_v2.liquid"), "w", encoding="utf-8").write(md)
print("agents.md.liquid chars", len(md))

q2 = """
query($id: ID!) { page(id: $id) { id title handle body } }
"""
pg = gql(q2, {"id": "gid://shopify/Page/173672923430"})
if "errors" in pg:
    print("page ERR", pg["errors"][:1])
else:
    p = pg["data"]["page"]
    io.open(os.path.join(DIST, "cite_page_body_before_doi_v2.html"), "w", encoding="utf-8").write(p["body"])
    print("cite page:", p["title"], "| body chars", len(p["body"]))
    print("first 900 chars:\n", p["body"][:900])
