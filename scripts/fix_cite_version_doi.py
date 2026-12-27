# -*- coding: utf-8 -*-
"""修正 /pages/cite-reewii-open-data 上「Version DOI for v2.4.0: 10.5281/zenodo.25290889」的错误映射。

真值：v2.4.0 = 10.5281/zenodo.25448057；v2.2.0 = 10.5281/zenodo.25290889。
"""
import io
import json
import os
import sys
import urllib.parse
import urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo"
env = {}
for line in io.open(os.path.join(ROOT, ".env"), encoding="utf-8-sig"):
    line = line.strip()
    if line and not line.startswith("#") and "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()

SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
PAGE_ID = "gid://shopify/Page/173672923430"


def tok(cid, sec):
    b = urllib.parse.urlencode({"grant_type": "client_credentials",
                                "client_id": cid, "client_secret": sec}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


H = {"X-Shopify-Access-Token": tok(env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"]),
     "Content-Type": "application/json"}


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p, headers=H), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


body = gql("query{ page(id:\"%s\"){ id handle body } }" % PAGE_ID)["page"]["body"]
before = body

OLD_A = "Version DOI for v2.4.0: 10.5281/zenodo.25290889"
NEW_A = "Version DOI for v2.4.0: 10.5281/zenodo.25448057 (v2.2.0 was 10.5281/zenodo.25290889)"
if OLD_A in body:
    body = body.replace(OLD_A, NEW_A)
else:
    print("pattern A not found - dumping candidates")
    import re
    for m in re.finditer(r"25290889", body):
        print("  ...", body[max(0, m.start() - 160):m.start() + 80].replace("\n", " "), "...")
    sys.exit(1)

MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
  page { handle updatedAt } userErrors { field message } } }'''
r = gql(MUT, {"id": PAGE_ID, "page": {"body": body}})["pageUpdate"]
print("userErrors:", r["userErrors"])
print("bytes %d -> %d" % (len(before.encode()), len(body.encode())))
if r["userErrors"]:
    sys.exit(1)
