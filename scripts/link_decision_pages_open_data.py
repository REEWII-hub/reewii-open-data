# -*- coding: utf-8 -*-
"""在 /pages/open-data 首屏插入 Decision pages 一行，给两个新页导爬虫入口"""
import io, json, os, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"]; VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


MARK = "which version to quote.</p>"
BLOCK = (MARK + "\n"
         '<p class="rw-d-byline" style="margin-top:-6px"><strong>Decision pages</strong> '
         '&mdash; one question, one answer: '
         '<a href="/pages/apartment-furniture-clearance-chart">apartment furniture clearance chart</a> '
         '(what fits in a studio, a 1-bed and a 2-bed, built from the clearance tables) and '
         '<a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline clearance</a> '
         '(where the two numbers actually differ, row by row).</p>')

node = gql("""query{ pages(first:3, query:"handle:open-data"){ nodes{ id handle body } } }""")["data"]["pages"]["nodes"]
node = next(n for n in node if n["handle"] == "open-data")
body = node["body"]

os.makedirs(BASE + r"\dist\shopify-backup", exist_ok=True)
bak = BASE + r"\dist\shopify-backup\page-open-data-before-decision-row.html.bak"
if not os.path.exists(bak):
    io.open(bak, "w", encoding="utf-8").write(body)
    print("backup ->", bak)

if "apartment-furniture-clearance-chart" in body:
    print("already linked, skip write"); raise SystemExit

if body.count(MARK) != 1:
    print("ANCHOR COUNT", body.count(MARK)); raise SystemExit(1)

new = body.replace(MARK, BLOCK)
r = gql("""mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ handle } userErrors{ field message } } }""",
        {"id": node["id"], "page": {"body": new}})
print("userErrors:", r["data"]["pageUpdate"]["userErrors"])
print("len", len(body), "->", len(new))
