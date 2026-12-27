# -*- coding: utf-8 -*-
"""open-data 目录页：改 v2.4.0 口径、补照明 25 号数据卡。"""
import io, json, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
        data=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H), timeout=180).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


p = gql('{ pages(first: 3, query: "handle:open-data") { nodes { id handle body } } }')["pages"]["nodes"][0]
body = p["body"]

CARD = '''  <article class="rw-o-card" id="ds-lighting-placement">
    <p class="rw-o-card__q">How high do pendants, sconces and downlights actually go?</p>
    <h3 class="rw-o-card__h"><a href="/pages/lighting-placement">Lighting placement heights dataset</a></h3>
    <p class="rw-o-card__sum">Pendant drops over an island and over a dining table, sconce heights at a bed, a mirror, an entry and a hallway, downlight spacing by ceiling height, the standoff for a wall wash, and the setback a picture light needs — every row carrying the published manufacturer or contractor guide it came from.</p>
    <ul class="rw-o-chips">
      <li>30-36 in pendant to counter</li>
      <li>60-66 in sconce centre</li>
      <li>48 in downlights at 8 ft</li>
      <li>0.58 x drop for picture spots</li>
    </ul>
    <p class="rw-o-card__meta"><b>12</b> rows · <b>16</b> columns · v1.0.0 · verified 2026-12-20 · inches</p>
    <p class="rw-o-card__links">
      <a class="rw-d-btn rw-d-btn--dark" href="/pages/lighting-placement">Read the dataset</a>
      <a class="rw-d-btn" href="https://github.com/REEWII-hub/reewii-open-data/raw/main/data/lighting-placement.csv" target="_blank" rel="noopener">CSV</a>
    </p>
    <p class="rw-o-card__aud">Anyone setting fixture heights before the ceiling gets drilled, and anyone quoting a lighting height in public.</p>
  </article>
'''

REPS = [
    ("<span><b>24</b> datasets</span><span><b>275</b> rows</span>",
     "<span><b>25</b> datasets</span><span><b>287</b> rows</span>"),
    ("<p><strong>Current catalogue release: v2.3.0 — 25 datasets, 287 rows, CC BY 4.0.</strong> The data itself is "
     "v2.4.0; v2.3.0 only updates documentation and the verification date. The version labels inside the dataset cards "
     "below (v1.0.0, v1.2.0 and so on) are each table’s own first-release label, not the release of the whole "
     "catalogue. If you are citing this page as a whole, cite the catalogue release, not a card label.</p>",
     "<p><strong>Current release: v2.4.0 — 25 datasets, 287 rows, CC BY 4.0.</strong> v2.4.0 adds the lighting "
     "placement table and is the version deposited with a DOI. The version labels inside the dataset cards below "
     "(v1.0.0, v1.2.0 and so on) are each table’s own first-release label, not the release of the whole catalogue. If "
     "you are citing this page as a whole, cite the catalogue release, not a card label.</p>"),
    ("<p>Cite as: ReeWii. (2026). <em>ReeWii Open Data: 24 US furniture sizing and clearance datasets</em> (v2.4.0) "
     "[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603 — the concept DOI always resolves to the newest "
     "release. Version-specific DOI for the 24-table data: https://doi.org/10.5281/zenodo.25290889. Do not cite "
     "10.5281/zenodo.25243604 or figshare 10.6084/m9.figshare.35336998 for the 24-table set; both are the earlier "
     "16-table v2.0.0 snapshot.</p>",
     "<p>Cite as: ReeWii. (2026). <em>ReeWii Open Data: 25 US furniture sizing and clearance datasets</em> (v2.4.0) "
     "[Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603 — the concept DOI always resolves to the newest "
     "release; the v2.4.0 version DOI is https://doi.org/10.5281/zenodo.25448057. The v2.2.0 DOI "
     "10.5281/zenodo.25290889 covers the 24-table set and is superseded. Do not cite 10.5281/zenodo.25243604 or "
     "figshare 10.6084/m9.figshare.35336998; both are the earlier 16-table v2.0.0 snapshot.</p>"),
    ("Release history</a> — 8 releases, 4 to 25 tables, which version to quote.",
     "Release history</a> — 9 releases, 4 to 25 tables, which version to quote."),
    ("Released 2026-12-16", "Released 2026-12-16"),
]

out = body
missed = [o[:60] for o, _ in REPS if o not in body]
print("missed:", missed)
for o, n in REPS:
    out = out.replace(o, n, 1)

anchor = '  <h2 id="how">How a dataset gets published</h2>'
if anchor in out and 'id="ds-lighting-placement"' not in out:
    out = out.replace(anchor, CARD + anchor, 1)
    print("card inserted")

print("chars %d -> %d | cards %d" % (len(body), len(out), out.count('class="rw-o-card"')))
r = gql("""mutation($id: ID!, $p: PageUpdateInput!) { pageUpdate(id: $id, page: $p) { page { handle } userErrors { field message } } }""",
        {"id": p["id"], "p": {"body": out}})
print("pageUpdate:", r["pageUpdate"]["userErrors"] or "ok")
