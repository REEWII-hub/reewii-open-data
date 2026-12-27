# -*- coding: utf-8 -*-
"""读取/追加变更日志页。inspect 打印结构，apply 追加 v2.4.0 条目。"""
import io, json, sys, urllib.parse, urllib.request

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


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


p = gql('{ pages(first: 3, query: "handle:open-data-changelog") { nodes { id handle body } } }')["pages"]["nodes"][0]
body = p["body"]
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\changelog-body.html", "w", encoding="utf-8").write(body)
print(p["id"], len(body), "chars")
mode = sys.argv[1] if len(sys.argv) > 1 else "inspect"
if mode == "inspect":
    print(body[:2600])
else:
    REPS = [
        ('<p class="meta">Last checked 2026-12-20 · Bundle release 2.3.0 · CC BY 4.0</p>',
         '<p class="meta">Last checked 2026-12-20 · Bundle release 2.4.0 · CC BY 4.0</p>'),

        ('the ReeWii Open Data bundle is at release 2.3.0 (24 datasets, 275 rows, 2026-12-17). It grew from four '
         'datasets and 54 rows on 2026-12-15 in eight releases; two later releases only added documentation, not '
         'rows. The version deposited with a DOI is 2.2.0 — same 24 datasets, same 275 rows.',
         'the ReeWii Open Data bundle is at release 2.4.0 (25 datasets, 287 rows, 2026-12-20). It grew from four '
         'datasets and 54 rows on 2026-12-15 in nine releases; two of them only added documentation, not rows. The '
         'version deposited with a DOI is 2.4.0 — same 25 datasets, same 287 rows.'),

        ('<p><strong>The claim:</strong> 24 datasets, 275 rows, 8 releases between 2026-12-15 and 2026-12-17, no rows '
         'withdrawn since first publication.',
         '<p><strong>The claim:</strong> 25 datasets, 287 rows, 9 releases between 2026-12-15 and 2026-12-20, no rows '
         'withdrawn since first publication.'),

        ('<td><code>2.3.0</code></td>\n<td>2026-12-17 08:13</td>\n<td>24</td>\n<td>275</td>\n<td>Static table explorer '
         'published, field dictionary for every table. <strong>Data unchanged</strong> — no row added, removed or '
         'edited.</td>\n</tr>\n</table>',
         '<td><code>2.3.0</code></td>\n<td>2026-12-17 08:13</td>\n<td>24</td>\n<td>275</td>\n<td>Static table explorer '
         'published, field dictionary for every table. <strong>Data unchanged</strong> — no row added, removed or '
         'edited.</td>\n</tr>\n<tr>\n<td><code>2.4.0</code></td>\n<td>2026-12-20</td>\n<td>25</td>\n<td>287</td>\n'
         '<td>Lighting placement table added: 12 rows on pendant, sconce, downlight and picture-light heights, each '
         'row carrying the published manufacturer or contractor guide it came from. Existing 24 tables unchanged. '
         'Zenodo deposit republished as v2.4.0, version DOI <code>10.5281/zenodo.25448057</code>.</td>\n</tr>\n</table>'),

        ('<li>\n<strong>Bundle release</strong> (2.3.0) — the whole set.',
         '<li>\n<strong>Bundle release</strong> (2.4.0) — the whole set.'),

        ('<li>\n<strong>DOI deposit</strong> (2.2.0) — the version that has a persistent identifier. Same 24 datasets and '
         '275 rows as 2.3.0; 2.3.0 added documentation only. If your reference manager needs a DOI, cite 2.2.0 and say '
         'so.</li>',
         '<li>\n<strong>DOI deposit</strong> (2.4.0) — the version that has a persistent identifier: same 25 datasets '
         'and 287 rows as the bundle. Version DOI <code>10.5281/zenodo.25448057</code>, concept DOI '
         '<code>10.5281/zenodo.25243603</code>. The previous deposit, 2.2.0, held 24 datasets and 275 rows; cite it '
         'only if you are quoting work done before 2026-12-20.</li>'),

        ('All 24 are still at their first published version',
         'All are still at their first published version'),

        ('<td>24 datasets, 275 rows, version 2.2.0, CC BY 4.0. Version DOI for v2.2.0: <code>10.5281/zenodo.25290889</code>.',
         '<td>25 datasets, 287 rows, version 2.4.0, CC BY 4.0. Version DOI for v2.4.0: '
         '<code>10.5281/zenodo.25448057</code>; v2.2.0 was <code>10.5281/zenodo.25290889</code>.'),

        ('<td>24 tables, 275 rows, version 2.2.0, CC BY 4.0.</td>',
         '<td>Copy still at 24 tables, 275 rows, version 2.2.0, CC BY 4.0 — not yet refreshed to 2.4.0. Use Zenodo '
         'for the 25-table set.</td>'),

        ('never figshare for the full 24.', 'never figshare for the full 25.'),
    ]
    missed = [o[:60] for o, _ in REPS if o not in body]
    print("missed:", missed)
    new = body
    for o, n in REPS:
        new = new.replace(o, n, 1)
    left = [s for s in ("2.3.0 (24 datasets", "8 releases", "full 24.") if s in new]
    print("residual:", left, "| len", len(body), "->", len(new))
    r = gql("""mutation($id: ID!, $p: PageUpdateInput!) { pageUpdate(id: $id, page: $p) { page { handle } userErrors { field message } } }""",
            {"id": p["id"], "p": {"body": new}})
    print("pageUpdate:", r["pageUpdate"]["userErrors"] or "ok")
