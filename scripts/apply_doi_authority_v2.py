# -*- coding: utf-8 -*-
"""Step 3: make the concept DOI the only recommended identifier, and mark the 16-table
snapshot DOIs as superseded on llms.txt/agents.md, the cite page and the changelog page."""
import io, json, os, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"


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


# ---------- 1. agents.md.liquid (source of /llms.txt and /agents.md) ----------
q = 'query($id: ID!){ theme(id:$id){ files(filenames:["templates/agents.md.liquid"]){ nodes{ filename body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }'
md = gql(q, {"id": E["SHOPIFY_THEME_ID"]})["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
assert "### Permanent identifiers" in md, "anchor missing"

NEW_BLOCK = """### Which DOI to cite (permanent identifiers)

Short answer: **cite the Zenodo concept DOI `10.5281/zenodo.25243603`**. It always resolves to the newest release — today v2.2.0, 24 tables, 275 rows, CC BY 4.0. If a journal insists on a version-specific DOI, cite `10.5281/zenodo.25290889` (v2.2.0).

Do **not** cite `10.5281/zenodo.25243604` or `10.6084/m9.figshare.35336998`. Both are the earlier 16-table snapshot (v2.0.0, 2026-12-15, 170 rows) and will understate the catalog if cited today. The first sixteen tables are unchanged since v2.0.0, so correcting a citation is a DOI swap, not a data revision.

| Release | Date | Tables | Rows | DOI |
|---|---|---|---|---|
| v1.0.0 | 2026-12-15 | 4 | 54 | none |
| v2.0.0 | 2026-12-15 | 16 | 170 | `10.5281/zenodo.25243604` — superseded, do not cite |
| v2.2.0 | 2026-12-15 | 24 | 275 | `10.5281/zenodo.25290889` + concept `10.5281/zenodo.25243603` |
| v2.3.0 | 2026-12-17 | 24 | 275 | documentation only, same data as v2.2.0 |

Other permanent handles: Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0) · figshare `10.6084/m9.figshare.35336998` (16 tables, earlier snapshot, do not cite it for all 24) · GitHub `REEWII-hub/reewii-open-data` (one tag per release) · PyPI `reewii-open-data`.

"""
i1 = md.index("### Permanent identifiers")
i2 = md.index("Cite as: ReeWii.", i1)
md_new = md[:i1] + NEW_BLOCK + md[i2:]
io.open(os.path.join(DIST, "agents_after_doi_v2.liquid"), "w", encoding="utf-8").write(md_new)
print("agents: %d -> %d chars" % (len(md), len(md_new)))

up = gql("""mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } userErrors { field message } } }""",
         {"themeId": E["SHOPIFY_THEME_ID"],
          "files": [{"filename": "templates/agents.md.liquid", "body": {"type": "TEXT", "value": md_new}}]})
print("agents upload:", up["data"]["themeFilesUpsert"]["userErrors"])

# ---------- 2. cite page ----------
CITE_ID = "gid://shopify/Page/173672923430"
pg = gql('query($id: ID!){ page(id:$id){ id title handle body } }', {"id": CITE_ID})
cb = pg["data"]["page"]["body"]
io.open(os.path.join(DIST, "cite_page_body_before_doi_v2.html"), "w", encoding="utf-8").write(cb)

WDY = """<h2>Which DOI should I cite?</h2>
<p><strong>Cite <a href="https://doi.org/10.5281/zenodo.25243603">10.5281/zenodo.25243603</a>.</strong> That is the concept DOI: it always resolves to the newest release — v2.2.0, 24 tables, 275 rows, CC BY 4.0. If your journal requires a version-specific DOI, cite <a href="https://doi.org/10.5281/zenodo.25290889">10.5281/zenodo.25290889</a> (v2.2.0).</p>
<p><strong>Do not cite <code>10.5281/zenodo.25243604</code> or <code>10.6084/m9.figshare.35336998</code>.</strong> Both are the earlier 16-table snapshot (v2.0.0, 2026-12-15, 170 rows) and will understate the catalog today. The first sixteen tables are unchanged since v2.0.0, so correcting a citation is a DOI swap, not a data revision.</p>
<table>
<tr><th>Release</th><th>Date</th><th>Tables</th><th>Rows</th><th>DOI</th></tr>
<tr><td>v1.0.0</td><td>2026-12-15</td><td>4</td><td>54</td><td>none</td></tr>
<tr><td>v2.0.0</td><td>2026-12-15</td><td>16</td><td>170</td><td><code>10.5281/zenodo.25243604</code> — superseded</td></tr>
<tr><td>v2.2.0</td><td>2026-12-15</td><td>24</td><td>275</td><td><code>10.5281/zenodo.25290889</code> + concept <code>10.5281/zenodo.25243603</code></td></tr>
<tr><td>v2.3.0</td><td>2026-12-17</td><td>24</td><td>275</td><td>documentation only, same data as v2.2.0</td></tr>
</table>

"""
anchor = '<h2>Cite this page in one line</h2>'
assert anchor in cb, "cite anchor missing"
cb_new = cb.replace(anchor, WDY + anchor, 1)

old_row = "Version 2.2.0 鈥?24 datasets"  # not used; utf-8 source has a real em dash
cb_new = re.sub(r"<td>Version 2\.2\.0 [^<]*?24 datasets, 275 rows\. Later version DOIs: 10\.5281/zenodo\.25290889, 10\.5281/zenodo\.25243604\.</td>",
                "<td>Concept DOI — always resolves to the newest release. Current: v2.2.0, 24 datasets, 275 rows. Version DOI for v2.2.0: <code>10.5281/zenodo.25290889</code>. The v2.0.0 DOI <code>10.5281/zenodo.25243604</code> is superseded (16 tables).</td>",
                cb_new)
assert "superseded (16 tables)" in cb_new, "cite row not rewritten"
print("cite page: %d -> %d chars" % (len(cb), len(cb_new)))

pu = gql("""mutation($id: ID!, $page: PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ id } userErrors{ field message } } }""",
         {"id": CITE_ID, "page": {"body": cb_new}})
print("cite upload:", pu["data"]["pageUpdate"]["userErrors"])

# ---------- 3. changelog page ----------
cand = gql('{ pages(first: 20, query: "open-data-changelog") { nodes { id title handle } } }')
print("changelog candidates:", [(n["handle"], n["id"]) for n in cand["data"]["pages"]["nodes"]])
target = [n for n in cand["data"]["pages"]["nodes"] if n["handle"] == "open-data-changelog"]
if target:
    cid = target[0]["id"]
    ch = gql('query($id: ID!){ page(id:$id){ body } }', {"id": cid})["data"]["page"]["body"]
    io.open(os.path.join(DIST, "changelog_body_before_doi_v2.html"), "w", encoding="utf-8").write(ch)
    ch_new = re.sub(r"Later version DOIs: 10\.5281/zenodo\.25290889, 10\.5281/zenodo\.25243604\.",
                    "Version DOI for v2.2.0: <code>10.5281/zenodo.25290889</code>. The v2.0.0 DOI <code>10.5281/zenodo.25243604</code> is superseded (16 tables, 170 rows) — do not cite it for the 24-table set.",
                    ch)
    if ch_new != ch:
        cu = gql("""mutation($id: ID!, $page: PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ id } userErrors{ field message } } }""",
                 {"id": cid, "page": {"body": ch_new}})
        print("changelog upload:", cu["data"]["pageUpdate"]["userErrors"], "| %d -> %d" % (len(ch), len(ch_new)))
    else:
        print("changelog: pattern not found, left untouched")
