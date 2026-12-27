# -*- coding: utf-8 -*-
"""修正标题含 & 造成的双重转义：meta 与正文里的 " & " 改为 " and "（保留 seo.title 不动）。"""
import io, json, os, re, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


rows, cur = [], None
while True:
    after = ', after: "%s"' % cur if cur else ""
    c = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { id handle title '
            'descriptionHtml seo { title description } } } }' % after)["collections"]
    rows += c["nodes"]
    if not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]

MUT = '''mutation u($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle } userErrors { field message } } }'''
fix, ok = [], 0
for x in rows:
    meta = x["seo"]["description"] or ""
    html = x["descriptionHtml"] or ""
    nm = re.sub(r"\s&\s", " and ", meta)
    nh = re.sub(r"\s&\s", " and ", html)
    if nm == meta and nh == html:
        continue
    fix.append(x["handle"])
    inp = {"id": x["id"], "seo": {"title": x["seo"]["title"] or "", "description": nm}}
    if nh != html:
        inp["descriptionHtml"] = nh
    r = gql(MUT, {"input": inp})["collectionUpdate"]
    if r["userErrors"]:
        print("FAIL", x["handle"], r["userErrors"])
    else:
        ok += 1
print("touched:", len(fix), "| ok:", ok)
print("sample:", fix[:8])
