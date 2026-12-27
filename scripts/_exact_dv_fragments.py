# -*- coding: utf-8 -*-
"""打印三个页面里 Dataverse 的精确片段（带 repr），用于构造替换串。"""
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


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    return r["data"]


for h in ["open-data", "cite-reewii-open-data", "open-data-changelog"]:
    body = gql('{ pages(first: 1, query: "handle:%s") { nodes { body } } }' % h)["pages"]["nodes"][0]["body"]
    print("\n######", h)
    for m in re.finditer(r"Dataverse|dataverse", body):
        s = max(0, m.start() - 120)
        frag = body[s:m.start() + 330]
        print("  >>>", repr(frag)[:700])
