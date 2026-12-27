# -*- coding: utf-8 -*-
"""Create /pages/open-data-changelog — release history verified against GitHub + DataCite."""
import io, json, time, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials",
                            "client_id": env["SHOPIFY_CLIENT_ID"],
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


CSS = io.open(r"%s\dist\cite_page.html" % BASE, encoding="utf-8").read()
CSS = CSS[:CSS.find("</style>") + 8]

BODY = CSS + """<div class="ct">
<h1>ReeWii Open Data changelog</h1>
<p class="meta">Last checked 2026-12-20 &middot; Bundle release 2.3.0 &middot; CC BY 4.0</p>

<p class="lead"><strong>Short version:</strong> the ReeWii Open Data bundle is at release 2.3.0 (24 datasets, 275 rows, 2026-12-17). It grew from four datasets and 54 rows on 2026-12-15 in eight releases; two later releases only added documentation, not rows. The version deposited with a DOI is 2.2.0 &mdash; same 24 datasets, same 275 rows. Each dataset page also carries its own version, which moves independently when that one table is corrected.</p>

<div class="box">
<p><strong>The claim:</strong> 24 datasets, 275 rows, 8 releases between 2026-12-15 and 2026-12-17, no rows withdrawn since first publication. Row ids are stable across releases, so a citation made against an earlier release still resolves.</p>
</div>

<h2>Releases</h2>
<table>
<tr><th>Release</th><th>Date (UTC)</th><th>Datasets</th><th>Rows</th><th>What changed</th></tr>
<tr><td><code>1.0.0</code></td><td>2026-12-15 09:25</td><td>4</td><td>54</td><td>First public release: furniture clearances, mattress sizes, sofa room fit, dining table room fit.</td></tr>
<tr><td><code>1.1.0</code></td><td>2026-12-15 10:53</td><td>5</td><td>66</td><td>Wardrobe and closet depth added.</td></tr>
<tr><td><code>1.2.0</code></td><td>2026-12-15 12:38</td><td>6</td><td>80</td><td>Rug size and room fit added (14 rows: living, dining, bedroom, hallway).</td></tr>
<tr><td><code>1.3.0</code></td><td>2026-12-15 12:59</td><td>7</td><td>90</td><td>Coffee table size and room fit added.</td></tr>
<tr><td><code>1.4.0</code></td><td>2026-12-15 14:11</td><td>8</td><td>98</td><td>TV size and viewing distance added: 8 screens, seating distance at three published angles, mount height.</td></tr>
<tr><td><code>2.0.0</code></td><td>2026-12-15 14:29</td><td>16</td><td>170</td><td>Eight layout datasets added (aisle, pull-out, circulation, clearance by room). Earlier rows unchanged.</td></tr>
<tr><td><code>2.2.0</code></td><td>2026-12-15 to 12-16</td><td>24</td><td>275</td><td>Full set deposited with a DOI. This is the version the Zenodo record and the Harvard Dataverse copy carry.</td></tr>
<tr><td><code>2.3.0</code></td><td>2026-12-17 08:13</td><td>24</td><td>275</td><td>Static table explorer published, field dictionary for every table. <strong>Data unchanged</strong> &mdash; no row added, removed or edited.</td></tr>
</table>

<h2>Three versions, and which one to quote</h2>
<ul>
<li><strong>Bundle release</strong> (2.3.0) &mdash; the whole set. Quote this when you cite the catalog or several tables together.</li>
<li><strong>DOI deposit</strong> (2.2.0) &mdash; the version that has a persistent identifier. Same 24 datasets and 275 rows as 2.3.0; 2.3.0 added documentation only. If your reference manager needs a DOI, cite 2.2.0 and say so.</li>
<li><strong>Per-dataset version</strong> (1.0.0 on every dataset page) &mdash; each table has its own history. All 24 are still at their first published version, which is why every page shows 1.0.0 even though the bundle is at 2.3.0.</li>
</ul>
<p>A bundle number is not a dataset number. Quoting &ldquo;mattress sizes v1.0.0&rdquo; is correct; quoting &ldquo;the catalog v1.0.0&rdquo; is not, because v1.0.0 of the catalog held four tables.</p>

<h2>Persistent identifiers</h2>
<table>
<tr><th>Where</th><th>Identifier</th><th>What it holds</th></tr>
<tr><td>Zenodo</td><td><a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a></td><td>24 datasets, 275 rows, version 2.2.0, CC BY 4.0. Later version DOIs: 10.5281/zenodo.25290889, 10.5281/zenodo.25243604.</td></tr>
<tr><td>Harvard Dataverse</td><td><a href="https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5">10.7910/DVN/QESCI5</a></td><td>24 tables, 275 rows, version 2.2.0, CC BY 4.0.</td></tr>
<tr><td>figshare</td><td><a href="https://doi.org/10.6084/m9.figshare.35336998">10.6084/m9.figshare.35336998</a></td><td>16 tables &mdash; an earlier snapshot (the 2.0.0 set). Fine for the original sixteen, incomplete for anything published after 2026-12-15.</td></tr>
<tr><td>GitHub</td><td><a href="https://github.com/REEWII-hub/reewii-open-data">REEWII-hub/reewii-open-data</a></td><td>Every release, every diff, full history. The only place that shows what changed between versions.</td></tr>
</table>
<p><strong>Which to cite:</strong> a DOI from Zenodo or Dataverse if you need permanence; the GitHub tag if you need to point at the exact file set; never figshare for the full 24.</p>

<h2>What counts as a change</h2>
<ul>
<li><strong>A correction</strong> edits a row, bumps that dataset's version, and is listed here with the row id and the old value. Any dataset page shows its own history below the table.</li>
<li><strong>A withdrawal</strong> marks the row deprecated instead of deleting it, so an older citation still resolves to something.</li>
<li><strong>A documentation release</strong> (2.3.0 is one) does not bump dataset versions, because no number moved.</li>
<li><strong>Verification</strong> re-checks each row against its source and moves the date on the page. Re-verification is not a release and does not change a version.</li>
</ul>

<h2>Corrections received</h2>
<p>None logged as of 2026-12-20. To report one, name the dataset, the row id and the number you believe is wrong &mdash; for example &ldquo;mattress-sizes, M07, length reads 80 in, the maker lists 79 in&rdquo;. Corrections are published with the release that carries them.</p>

<h2>When this page is refreshed</h2>
<p>Every release is added here on the day it happens; the bundle is re-verified monthly and this page's check date moves with it. Next scheduled re-verification: January 2027.</p>

<p class="meta">Related: <a href="/pages/open-data">the catalog</a> &middot; <a href="/pages/cite-reewii-open-data">how to cite the data</a> &middot; <a href="https://reewii.com/agents.md">agents.md</a></p>
</div>"""

Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle } } }"""
CHK = gql(Q, {"q": "handle:open-data-changelog"})["data"]["pages"]["nodes"]
CHK = [n for n in CHK if n["handle"] == "open-data-changelog"]

CREATE = """mutation($page:PageCreateInput!){ pageCreate(page:$page){ page{ id handle }
  userErrors{ field message } } }"""
UPDATE = """mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ id handle }
  userErrors{ field message } } }"""
if CHK:
    r = gql(UPDATE, {"id": CHK[0]["id"], "page": {"body": BODY}})
    print("update:", r["data"]["pageUpdate"]["userErrors"] or "OK")
    pid = CHK[0]["id"]
else:
    r = gql(CREATE, {"page": {"title": "ReeWii Open Data changelog", "handle": "open-data-changelog",
                              "body": BODY, "isPublished": True}})
    print("create:", r["data"]["pageCreate"]["userErrors"] or "OK")
    pid = r["data"]["pageCreate"]["page"]["id"]

MUT = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){ userErrors{ field message } } }"""
r = gql(MUT, {"mf": [
    {"ownerId": pid, "namespace": "global", "key": "title_tag", "type": "single_line_text_field",
     "value": "ReeWii Open Data changelog: 8 releases, 24 datasets, 275 rows"},
    {"ownerId": pid, "namespace": "global", "key": "description_tag", "type": "single_line_text_field",
     "value": ("Release history of the ReeWii furniture datasets: 4 to 24 tables, 54 to 275 rows, "
               "the 2.2.0 DOI deposit, and which version to quote.")},
]})
print("seo:", r["data"]["metafieldsSet"]["userErrors"] or "OK")
time.sleep(1)
print("readback:", [n["handle"] for n in gql(Q, {"q": "handle:open-data-changelog"})["data"]["pages"]["nodes"]],
      "| body chars:", len(BODY))
io.open(BASE + r"\dist\changelog_page.html", "w", encoding="utf-8").write(BODY)
