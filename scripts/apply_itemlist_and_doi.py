# -*- coding: utf-8 -*-
"""Upload rw-home-itemlist, patch theme.liquid + agents.md (DOI block). Idempotent."""
import io, json, urllib.request

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=120))


def get_file(name):
    r = gql("""query($id:ID!,$f:[String!]!){theme(id:$id){files(filenames:$f){nodes{filename
      body{... on OnlineStoreThemeFileBodyText{content}}}}}}""", {"id": THEME, "f": [name]})
    return r["data"]["theme"]["files"]["nodes"][0]["body"]["content"]


def put_file(name, content):
    q = """mutation($themeId:ID!,$files:[OnlineStoreThemeFilesUpsertFileInput!]!){
      themeFilesUpsert(themeId:$themeId, files:$files){
        upsertedThemeFiles{ filename } userErrors{ field message } } }"""
    r = gql(q, {"themeId": THEME, "files": [{"filename": name, "body": {"type": "TEXT", "value": content}}]})
    return r


# ---------- 1. snippet ----------
snip = io.open(DIST + r"\rw-home-itemlist.liquid", encoding="utf-8").read()
r = put_file("snippets/rw-home-itemlist.liquid", snip)
print("snippet upsert:", json.dumps(r.get("data", r), ensure_ascii=False)[:300])
back = get_file("snippets/rw-home-itemlist.liquid")
print("  readback chars:", len(back), "| identical:", back == snip)

# ---------- 2. theme.liquid render line ----------
th = get_file("layout/theme.liquid")
io.open(DIST + r"\theme_layout_before_itemlist.liquid", "w", encoding="utf-8").write(th)
anchor = "{%- if template.name == 'index' -%}\n  {%- render 'rw-home-schema' -%}"
add = "\n  {%- render 'rw-home-itemlist' -%}"
if "rw-home-itemlist" in th:
    print("theme.liquid: already patched")
elif anchor in th:
    th2 = th.replace(anchor, anchor + add, 1)
    io.open(DIST + r"\theme_layout_after_itemlist.liquid", "w", encoding="utf-8").write(th2)
    r = put_file("layout/theme.liquid", th2)
    print("theme patch:", json.dumps(r.get("data", r), ensure_ascii=False)[:300])
    back = get_file("layout/theme.liquid")
    print("  readback identical:", back == th2, "| chars", len(back))
else:
    print("!! anchor not found — needs manual inspection")

# ---------- 3. agents.md DOI block ----------
ag = get_file("templates/agents.md.liquid")
io.open(DIST + r"\agents_before_doi.liquid", "w", encoding="utf-8").write(ag)
ANCHOR = "[Full citation guide](https://reewii.com/pages/cite-reewii-open-data)"
DOI = """### Permanent identifiers

When a citation has to resolve outside this site, use a DOI:

- Zenodo, whole bundle v2.2.0 (24 tables, 275 rows): `10.5281/zenodo.25290889` — https://doi.org/10.5281/zenodo.25290889
- Zenodo concept DOI: `10.5281/zenodo.25243603` — always resolves to the newest version, so prefer it for a living reference
- Harvard Dataverse: `10.7910/DVN/QESCI5` — 24 tables, 275 rows, v2.2.0
- figshare: `10.6084/m9.figshare.35336998` — 16 tables only, an earlier snapshot; do not cite it for a table it does not contain
- PyPI: `reewii-open-data`

Cite as: ReeWii. "24 US furniture sizing and clearance datasets," v2.2.0. Zenodo (2026). https://doi.org/10.5281/zenodo.25290889. CC BY 4.0.

"""
if "10.5281/zenodo.25290889" in ag:
    print("agents.md: already patched")
elif ANCHOR in ag:
    ag2 = ag.replace(ANCHOR, DOI + ANCHOR, 1)
    io.open(DIST + r"\agents_after_doi.liquid", "w", encoding="utf-8").write(ag2)
    r = put_file("templates/agents.md.liquid", ag2)
    print("agents patch:", json.dumps(r.get("data", r), ensure_ascii=False)[:300])
    back = get_file("templates/agents.md.liquid")
    print("  readback identical:", back == ag2, "| chars", len(back), "| has DOI:", "10.5281" in back)
else:
    print("!! agents anchor not found")
