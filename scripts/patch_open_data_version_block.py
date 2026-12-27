# -*- coding: utf-8 -*-
"""Insert a 'current release + cite as' block near the top of /pages/open-data.

Reason: ChatGPT (E43) cited 'Version 1.0.0' because every dataset card carries a
per-table version label; the catalogue release was only stated far down the page.
"""
import io, json, os, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
PAGE = "gid://shopify/Page/173418971430"
ANCHOR = '</div>\n\n  <h2 id="catalogue">'

BLOCK = """</div>

<div class="rw-d-cite" id="current-release">
  <p><strong>Current catalogue release: v2.3.0 &mdash; 24 datasets, 275 rows, CC BY 4.0.</strong> The data itself is v2.2.0; v2.3.0 only updates documentation and the verification date. The version labels inside the dataset cards below (v1.0.0, v1.2.0 and so on) are each table&rsquo;s own first-release label, not the release of the whole catalogue. If you are citing this page as a whole, cite the catalogue release, not a card label.</p>
  <p>Cite as: ReeWii. (2026). <em>ReeWii Open Data: 24 US furniture sizing and clearance datasets</em> (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603 &mdash; the concept DOI always resolves to the newest release. Version-specific DOI for the 24-table data: https://doi.org/10.5281/zenodo.25290889. Do not cite 10.5281/zenodo.25243604 or figshare 10.6084/m9.figshare.35336998 for the 24-table set; both are the earlier 16-table v2.0.0 snapshot.</p>
  <p>Full citation formats (plain text, BibTeX, APA / MLA / Chicago) and quotable row ids: <a href="/pages/cite-reewii-open-data">How to cite this dataset</a>. Release-by-release history: <a href="/pages/open-data-changelog">release changelog</a>.</p>
</div>

  <h2 id="catalogue">"""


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
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


cur = gql('query($id: ID!){ page(id:$id){ body } }', {"id": PAGE})["data"]["page"]["body"]
print("current chars:", len(cur))

if 'id="current-release"' in cur:
    print("SKIP: block already present")
    raise SystemExit(0)

if ANCHOR not in cur:
    raise SystemExit("anchor not found: %r" % ANCHOR)

new = cur.replace(ANCHOR, BLOCK, 1)
print("new chars:", len(new))
io.open(os.path.join(DIST, "open_data_after_version_block.html"), "w", encoding="utf-8").write(new)

up = gql("""mutation($id: ID!, $page: PageUpdateInput!) {
  pageUpdate(id: $id, page: $page) { page { id handle updatedAt } userErrors { field message } } }""",
         {"id": PAGE, "page": {"body": new}})
print("userErrors:", up["data"]["pageUpdate"]["userErrors"])
print("updated:", up["data"]["pageUpdate"]["page"])
