# -*- coding: utf-8 -*-
"""把 templates/agents.md.liquid（Shopify 原生 /llms.txt 的来源）升到 v2.4.0。inspect | apply"""
import io, json, sys, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, THEME = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], env["SHOPIFY_THEME_ID"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        URL, data=json.dumps({"query": q, "variables": v or {}}).encode(), headers=H), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


F = "templates/agents.md.liquid"
q = 'query($id: ID!){ theme(id:$id){ files(filenames:["%s"]){ nodes{ body{ ... on OnlineStoreThemeFileBodyText { content } } } } } }' % F
md = gql(q, {"id": THEME})["theme"]["files"]["nodes"][0]["body"]["content"]
io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\agents_md_live.liquid",
        "w", encoding="utf-8").write(md)
print(F, len(md), "chars")
MODE = sys.argv[1] if len(sys.argv) > 1 else "inspect"

REPS = [
    ("today the catalogue release v2.3.0, whose data is v2.2.0 — 24 tables, 275 rows, CC BY 4.0. If a journal insists "
     "on a version-specific DOI, cite `10.5281/zenodo.25290889` (v2.2.0).",
     "today release v2.4.0 — 25 tables, 287 rows, CC BY 4.0. If a journal insists on a version-specific DOI, cite "
     "`10.5281/zenodo.25448057` (v2.4.0)."),
    ("| v2.3.0 | 2026-12-17 | 24 | 275 | documentation only, same data as v2.2.0 |",
     "| v2.3.0 | 2026-12-17 | 24 | 275 | documentation only, same data as v2.2.0 |\n"
     "| v2.4.0 | 2026-12-20 | 25 | 287 | lighting placement table added; `10.5281/zenodo.25448057` + concept `10.5281/zenodo.25243603` |"),
    ('Cite as: ReeWii. "24 US furniture sizing and clearance datasets," v2.2.0. Zenodo (2026). '
     'https://doi.org/10.5281/zenodo.25290889. CC BY 4.0.',
     'Cite as: ReeWii. "ReeWii Open Data: 25 US furniture sizing and clearance datasets," v2.4.0. Zenodo (2026). '
     'https://doi.org/10.5281/zenodo.25448057. CC BY 4.0. The v2.2.0 DOI `10.5281/zenodo.25290889` covers the '
     '24-table set and is superseded.'),
    ("for the catalog and for each of the 24 datasets", "for the catalog and for each of the 25 datasets"),
    ("eight releases from 4 tables / 54 rows (v1.0.0, 2026-12-15) to 24 tables / 275 rows (v2.3.0, 2026-12-17). The DOI "
     "deposit is v2.2.0 with the same 24 tables and 275 rows; v2.3.0 added documentation only. Each dataset page "
     "versions independently and all 24 are still at 1.0.0.",
     "nine releases from 4 tables / 54 rows (v1.0.0, 2026-12-15) to 25 tables / 287 rows (v2.4.0, 2026-12-20). The DOI "
     "deposit is v2.4.0 with the same 25 tables and 287 rows. Each dataset page versions independently and all 25 are "
     "still at 1.0.0."),
    ("Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0)",
     "Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0 — not yet refreshed to v2.4.0)"),
    ("do not cite it for all 24)", "do not cite it for all 25)"),
]

if MODE == "inspect":
    for i, line in enumerate(md.splitlines(), 1):
        if any(t in line for t in ("2.2.0", "2.3.0", "24 tables", "275 rows", "24 datasets", "24 US furniture",
                                   "eight releases", "all 24", "lighting", "25 tables")):
            print("%4d %s" % (i, line[:250]))
    print("\nanchors missing:", [o[:60] for o, _ in REPS if o not in md])
    raise SystemExit

out = md
for o, n in REPS:
    out = out.replace(o, n, 1)
# 数据集级引用示例里的版本号一起升
out = out.replace('Dataset," v2.2.0 (2026-12-20)', 'Dataset," v2.4.0 (2026-12-20)')

# 第 25 张表：照明定位，并把「Catalog of all datasets」顺延为 26
CAT = "25. [Catalog of all datasets](https://reewii.com/pages/open-data)"
LIGHT = ("25. [Lighting placement heights for pendants, sconces and downlights](https://reewii.com/pages/lighting-placement)\n"
         "    12 rows, each traced to the manufacturer or contractor guide it came from: pendants 30 to 36 in above a "
         "counter (66 to 72 in above the floor on a 36 in counter), sconces 60 to 66 in to centre and 48 to 60 in "
         "beside a bed, downlights spaced at half the ceiling height (48 in at 8 ft, 60 in at 10 ft), picture spots "
         "set back 0.58 times the drop from ceiling to art centre.\n"
         "    [lighting-placement.csv](https://github.com/REEWII-hub/reewii-open-data/raw/main/data/lighting-placement.csv)\n\n"
         "26. [Catalog of all datasets](https://reewii.com/pages/open-data)")
if CAT in out and "lighting-placement.csv" not in out:
    out = out.replace(CAT, LIGHT, 1)
    print("added lighting dataset entry, catalog renumbered 26")
if "lighting-placement" not in out:
    anchor = "[Release history](https://reewii.com/pages/open-data-changelog)"
    add = ("[Lighting placement](https://reewii.com/pages/lighting-placement) — 12-row table of pendant, sconce, "
           "downlight and picture-light heights, each row carrying the published guide it came from; part of v2.4.0.\n\n")
    if anchor in out:
        out = out.replace(anchor, add + anchor, 1)
        print("added lighting page link")
print("chars %d -> %d" % (len(md), len(out)))
up = gql("""mutation($themeId: ID!, $files: [OnlineStoreThemeFilesUpsertFileInput!]!) {
  themeFilesUpsert(themeId: $themeId, files: $files) { upsertedThemeFiles { filename } userErrors { field message } } }""",
         {"themeId": THEME, "files": [{"filename": F, "body": {"type": "TEXT", "value": out}}]})
print("userErrors:", up["themeFilesUpsert"]["userErrors"] or "ok")
