# -*- coding: utf-8 -*-
"""Rewrite the changelog page's misleading 'Later version DOIs' line (exact handle match)."""
import io, json, os, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
E = {}
for line in io.open(ENV, encoding="utf-8-sig"):
    line = line.strip()
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        E[k.strip()] = v.strip().strip('"').strip("'")
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


nodes, cursor = [], None
while True:
    q = 'query($c: String){ pages(first: 100, after: $c){ pageInfo{ hasNextPage endCursor } nodes{ id handle } } }'
    d = gql(q, {"c": cursor})["data"]["pages"]
    nodes += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cursor = d["pageInfo"]["endCursor"]
hit = [n for n in nodes if n["handle"] == "open-data-changelog"]
print("total pages", len(nodes), "| hit", hit)
if not hit:
    raise SystemExit("changelog page not found")
cid = hit[0]["id"]
ch = gql('query($id: ID!){ page(id:$id){ title body } }', {"id": cid})["data"]["page"]["body"]
io.open(os.path.join(DIST, "changelog_body_before_doi_v2.html"), "w", encoding="utf-8").write(ch)
print("changelog chars", len(ch), "| has old line:", "Later version DOIs" in ch)
ch_new = re.sub(r"Later version DOIs: 10\.5281/zenodo\.25290889, 10\.5281/zenodo\.25243604\.",
                'Version DOI for v2.2.0: <code>10.5281/zenodo.25290889</code>. The v2.0.0 DOI '
                '<code>10.5281/zenodo.25243604</code> is superseded (16 tables, 170 rows) &mdash; do not cite it for the 24-table set.',
                ch)
print("changed:", ch_new != ch)
if ch_new != ch:
    r = gql("""mutation($id: ID!, $page: PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ id } userErrors{ field message } } }""",
            {"id": cid, "page": {"body": ch_new}})
    print("upload:", r["data"]["pageUpdate"]["userErrors"], "| %d -> %d" % (len(ch), len(ch_new)))
