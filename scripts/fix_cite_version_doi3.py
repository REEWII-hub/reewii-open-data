# -*- coding: utf-8 -*-
"""cite 页版本表与引用句修正：v2.4.0 => 25448057 / 25 表 287 行 / 2026-12-20；补 v2.2.0 行。"""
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
V24, V22, CON = "10.5281/zenodo.25448057", "10.5281/zenodo.25290889", "10.5281/zenodo.25243603"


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


body = gql("query{ page(id:\"%s\"){ body } }" % PAGE_ID)["page"]["body"]
n0 = len(body.encode())

ROW_V24_OLD = """<tr>
<td>v2.4.0</td>
<td>2026-12-15</td>
<td>24</td>
<td>275</td>
<td>
<code>%s</code> + concept <code>%s</code>
</td>
</tr>""" % (V22, CON)

ROW_NEW = """<tr>
<td>v2.2.0</td>
<td>2026-12-15</td>
<td>24</td>
<td>275</td>
<td>
<code>%s</code> + concept <code>%s</code>
</td>
</tr>
<tr>
<td>v2.4.0</td>
<td>2026-12-20</td>
<td>25</td>
<td>287</td>
<td>
<code>%s</code> + concept <code>%s</code>
</td>
</tr>""" % (V22, CON, V24, CON)

EDITS = [
    (ROW_V24_OLD, ROW_NEW),
    ('cite <a href="https://doi.org/%s">%s</a> (v2.4.0)' % (V22, V22),
     'cite <a href="https://doi.org/%s">%s</a> (v2.4.0)' % (V24, V24)),
    ("Version DOI for v2.4.0: <code>%s</code>" % V22,
     "Version DOI for v2.4.0: <code>%s</code>" % V24),
    ('ReeWii. "ReeWii Open Data: 24 furniture dimension datasets," bundle release v2.3.0 (2026-12-17).',
     'ReeWii. "ReeWii Open Data: 25 furniture dimension datasets," bundle release v2.4.0 (2026-12-20).'),
    ('ReeWii. "ReeWii Open Data," v2.4.0 (2026-12-15). https://doi.org/%s</code>. Same 25 datasets, same 287 rows — 2.3.0 only added documentation.'
     % CON,
     'ReeWii. "ReeWii Open Data," v2.4.0 (2026-12-20). https://doi.org/%s</code>. Same 25 datasets, same 287 rows — 2.3.0 only added documentation.'
     % CON),
]

miss = []
for old, new in EDITS:
    if old in body:
        body = body.replace(old, new, 1)
        print("OK   %s" % old.split("\n")[0][:80])
    else:
        miss.append(old)
        print("MISS %s" % old.split("\n")[0][:80])
if miss:
    sys.exit("%d 处未匹配，未写入" % len(miss))

MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
  page { handle updatedAt } userErrors { field message } } }'''
r = gql(MUT, {"id": PAGE_ID, "page": {"body": body}})["pageUpdate"]
print("userErrors:", r["userErrors"], "| bytes %d -> %d" % (n0, len(body.encode())))
sys.exit(1 if r["userErrors"] else 0)
