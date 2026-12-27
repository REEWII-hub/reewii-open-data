# -*- coding: utf-8 -*-
"""Patch the cite page: version accuracy + changelog link."""
import io, json, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r


Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle body } } }"""
node = next(n for n in gql(Q, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
            if n["handle"] == "cite-reewii-open-data")
body = node["body"]

REPL = [
    ("Applies to version 1.0.0 of every dataset",
     "Dataset version 1.0.0 each &middot; bundle release 2.3.0"),

    ('<pre><code>ReeWii. "ReeWii Open Data: furniture dimension datasets," v1.0.0 (2026-12-15). https://reewii.com/pages/open-data</code></pre>',
     '<pre><code>ReeWii. "ReeWii Open Data: 24 furniture dimension datasets," bundle release v2.3.0 (2026-12-17). https://reewii.com/pages/open-data</code></pre>\n'
     '<p>If your reference manager wants a DOI, cite the deposited release instead: <code>ReeWii. "ReeWii Open Data," v2.2.0 (2026-12-15). https://doi.org/10.5281/zenodo.25243603</code>. Same 24 datasets, same 275 rows &mdash; 2.3.0 only added documentation. <a href="/pages/open-data-changelog">Release history</a>.</p>'),
]

OLD_IDS = body[body.find("<h2>Permanent identifiers and mirrors</h2>"):body.find("<h2>Machine-readable entry points</h2>")]
NEW_IDS = """<h2>Permanent identifiers</h2>
<table>
<tr><th>Where</th><th>Identifier</th><th>Version and contents</th></tr>
<tr><td>Zenodo</td><td><a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a></td><td>Version 2.2.0 &mdash; 24 datasets, 275 rows. Later version DOIs: 10.5281/zenodo.25290889, 10.5281/zenodo.25243604.</td></tr>
<tr><td>Harvard Dataverse</td><td><a href="https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5">10.7910/DVN/QESCI5</a></td><td>Version 2.2.0 &mdash; 24 tables, 275 rows.</td></tr>
<tr><td>figshare</td><td><a href="https://doi.org/10.6084/m9.figshare.35336998">10.6084/m9.figshare.35336998</a></td><td>16 tables &mdash; an earlier snapshot. Complete for the first sixteen datasets, incomplete after 2026-12-15. Do not cite it for all 24.</td></tr>
<tr><td>GitHub</td><td><a href="https://github.com/REEWII-hub/reewii-open-data">REEWII-hub/reewii-open-data</a></td><td>Version 2.3.0 at <code>main</code>; tags from v1.0.0 up. The only place that shows what changed between releases.</td></tr>
<tr><td>PyPI</td><td><a href="https://pypi.org/project/reewii-open-data/">reewii-open-data</a></td><td>Loader package, reads the CSVs by row id.</td></tr>
<tr><td>Catalog</td><td><a href="https://reewii.com/pages/open-data">reewii.com/pages/open-data</a></td><td>Every dataset with row count, columns and download links.</td></tr>
</table>
<p>Which one to cite: a DOI for permanence (Zenodo or Dataverse, both at 2.2.0), the GitHub tag when you need the exact file set, and never figshare when you mean all 24. <a href="/pages/open-data-changelog">Release history, release by release</a>.</p>

"""
assert OLD_IDS and "<h2>Permanent identifiers" in OLD_IDS, "identifiers block not found"
body = body.replace(OLD_IDS, NEW_IDS)
hits = 0
for old, new in REPL:
    if old in body:
        body = body.replace(old, new)
        hits += 1
    else:
        print("MISS:", old[:80])
print("simple replacements applied:", hits, "/", len(REPL))

UP = """mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ handle }
      userErrors{ field message } } }"""
r = gql(UP, {"id": node["id"], "page": {"body": body}})
print("pageUpdate:", r["data"]["pageUpdate"]["userErrors"] or "OK", "| new size", len(body))

# also link the changelog from the catalog page, right after the cite line
cnode = next(n for n in gql(Q, {"q": "handle:open-data"})["data"]["pages"]["nodes"] if n["handle"] == "open-data")
cbody = cnode["body"]
MARK = "open-data-changelog"
if MARK not in cbody:
    anchor = 'cite-reewii-open-data"></a>'
    i = cbody.find("cite-reewii-open-data")
    j = cbody.find("</p>", i)
    ins = (' <a href="/pages/open-data-changelog">Release history</a>'
           ' &mdash; 8 releases, 4 to 24 tables, which version to quote.')
    cbody2 = cbody[:j] + ins + cbody[j:]
    r = gql(UP, {"id": cnode["id"], "page": {"body": cbody2}})
    print("catalog page patch:", r["data"]["pageUpdate"]["userErrors"] or "OK")
else:
    print("catalog already links changelog")
