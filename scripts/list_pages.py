# -*- coding: utf-8 -*-
"""List all pages with handle/title/body length and whether they carry dataset markup."""
import io, json, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"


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
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"], "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())


rows = []
cursor = None
while True:
    q = """query($c: String) { pages(first: 50, after: $c) {
      pageInfo { hasNextPage endCursor }
      nodes { id handle title updatedAt body } } }"""
    d = gql(q, {"c": cursor})["data"]["pages"]
    for n in d["nodes"]:
        b = n["body"] or ""
        rows.append((n["handle"], n["title"], len(b),
                     '"@type": "Dataset"' in b or "'@type': 'Dataset'" in b,
                     "25243603" in b, n["updatedAt"], n["id"]))
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]

rows.sort(key=lambda r: -r[2])
print("total pages:", len(rows))
print("%-46s %-40s %7s %5s %5s %s" % ("handle", "title", "chars", "data", "doi", "updated"))
for h, t, n, ds, doi, up, i in rows:
    if n > 3000 or ds or "open-data" in h or "dimension" in h or "clearance" in h:
        print("%-46s %-40s %7d %5s %5s %s" % (h, t[:40], n, ds, doi, up))
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json", "w", encoding="utf-8").write(
    json.dumps([{"handle": r[0], "title": r[1], "chars": r[2], "dataset": r[3], "has_doi": r[4], "updated": r[5], "id": r[6]} for r in rows], ensure_ascii=False, indent=1))
