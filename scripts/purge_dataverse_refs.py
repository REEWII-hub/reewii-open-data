# -*- coding: utf-8 -*-
"""哈佛 Dataverse 存缴被撤：全站去引用，改指 Zenodo；同步主题 sameAs 与 agents.md。
用法：python purge_dataverse_refs.py [plan|apply]"""
import io, json, os, sys, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, THEME = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], "192958988582"
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"


def tok(cid, sec):
    b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": cid, "client_secret": sec}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


H_API = {"X-Shopify-Access-Token": tok(env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"]),
         "Content-Type": "application/json"}
H_TH = {"X-Shopify-Access-Token": tok(env["SHOPIFY_THEME_CLIENT_ID"], env["SHOPIFY_THEME_CLIENT_SECRET"]),
        "Content-Type": "application/json"}
THEME_BASE = "https://%s/admin/api/%s/themes/%s/assets" % (SHOP, VER, THEME)


def gql(q, v=None):
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p, headers=H_API), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


def get_asset(k):
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        THEME_BASE + ".json?asset[key]=" + urllib.parse.quote(k), headers=H_TH), timeout=60).read())["asset"]["value"]


def put_asset(k, v):
    p = json.dumps({"asset": {"key": k, "value": v}}).encode()
    return json.loads(urllib.request.urlopen(urllib.request.Request(
        THEME_BASE + ".json", data=p, headers=H_TH, method="PUT"), timeout=120).read())


DV_URL = "https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5"

OPEN_OLD = ('<p>The same 25 tables are deposited at <a href="%s" target="_blank" rel="noopener">Harvard Dataverse</a> '
            '(DOI 10.7910/DVN/QESCI5), so the data can be cited from a repository that outlives this site.</p>' % DV_URL)
OPEN_NEW = ('<p>The citable deposit is the Zenodo record — concept DOI <code>10.5281/zenodo.25243603</code>, always resolving '
            'to the newest release — so the data can be cited from a repository that outlives this site. A Harvard Dataverse '
            'copy made in December 2026 was withdrawn at the repository&rsquo;s request and is not a citable version.</p>')

CITE_OLD = ('<tr>\n<td>Harvard Dataverse</td>\n<td><a href="%s">10.7910/DVN/QESCI5</a></td>\n'
            '<td>Version 2.2.0 — 25 tables, 287 rows.</td>\n</tr>' % DV_URL)
CITE_NEW = ('<tr>\n<td>Harvard Dataverse</td>\n<td><code>10.7910/DVN/QESCI5</code> — withdrawn</td>\n'
            '<td>The December 2026 deposit was withdrawn at the repository&rsquo;s request under its content policy. '
            'The identifier no longer points at a supported deposit — do not cite it; cite Zenodo instead.</td>\n</tr>')

CITE_TAIL_OLD = ('Which one to cite: a DOI for permanence (Zenodo or Dataverse, both at 2.2.0), the GitHub tag when you need '
                 'the exact file set, and never figshare when you mean all 24.')
CITE_TAIL_NEW = ('Which one to cite: the Zenodo DOI for permanence (the Harvard Dataverse copy was withdrawn in December '
                 '2026), the GitHub tag when you need the exact file set, and never figshare when you mean all 24.')

CHA_OLD = ('<tr>\n<td>Harvard Dataverse</td>\n<td><a href="%s">10.7910/DVN/QESCI5</a></td>\n'
           '<td>Copy still at 24 tables, 275 rows, version 2.2.0, CC BY 4.0 — not yet refreshed to 2.4.0. '
           'Use Zenodo for the 25-table set.</td>\n</tr>' % DV_URL)
CHA_NEW = ('<tr>\n<td>Harvard Dataverse</td>\n<td><code>10.7910/DVN/QESCI5</code> — withdrawn</td>\n'
           '<td>The deposit was withdrawn at the repository&rsquo;s request in December 2026 (content type not supported '
           'there). It is not a citable version — use Zenodo.</td>\n</tr>')

CHA_V22_OLD = ('Full set deposited with a DOI. This is the version the Zenodo record and the Harvard Dataverse copy carry.')
CHA_V22_NEW = ('Full set deposited with a DOI. This is the version the Zenodo record carried; a Harvard Dataverse copy made '
               'from it in December 2026 was later withdrawn.')

CHA_TAIL_OLD = 'a DOI from Zenodo or Dataverse if you need permanence'
CHA_TAIL_NEW = 'the Zenodo DOI if you need permanence (the Harvard Dataverse copy was withdrawn)'

PAGES = {
    "open-data": [(OPEN_OLD, OPEN_NEW)],
    "cite-reewii-open-data": [(CITE_OLD, CITE_NEW), (CITE_TAIL_OLD, CITE_TAIL_NEW)],
    "open-data-changelog": [(CHA_OLD, CHA_NEW), (CHA_V22_OLD, CHA_V22_NEW), (CHA_TAIL_OLD, CHA_TAIL_NEW)],
}

ops, missing = [], 0
for h, pairs in PAGES.items():
    node = gql('{ pages(first: 1, query: "handle:%s") { nodes { id handle body } } }' % h)["pages"]["nodes"]
    if not node:
        print("PAGE MISSING", h)
        continue
    pid, body = node[0]["id"], node[0]["body"]
    new = body
    for old, rep in pairs:
        if old in new:
            new = new.replace(old, rep)
        else:
            missing += 1
            print("  !! not found in", h, "->", old[:70].replace("\n", " "))
    ops.append((h, pid, body, new))

print("\n=== PAGE PLAN (missing patterns: %d)" % missing)
for h, pid, old, new in ops:
    left = new.lower().count("dataverse")
    print("  %-24s %6d -> %6d chars | 'dataverse' left in body: %d" % (h, len(old), len(new), left))
    import re
    for m in re.finditer(r"[Dd]ataverse", new):
        print("      ctx:", re.sub(r"\s+", " ", new[max(0, m.start() - 90):m.start() + 120]))

sameas = get_asset("snippets/rw-sameas-sources.liquid")
DV_LINE = DV_URL + "|\n"
sa_new = sameas.replace(DV_LINE, "").replace("（与 figshare / Dataverse 并列的第四个数据集镜像）",
                                            "（与 figshare 并列的第三个数据集镜像）")
print("\n=== SAMEAS: 'dataverse' %d -> %d" % (sameas.lower().count("dataverse"), sa_new.lower().count("dataverse")))

ag = get_asset("templates/agents.md.liquid")
AG_OLD = ("Other permanent handles: Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0 — not yet refreshed "
          "to v2.4.0) · figshare `10.6084/m9.figshare.35336998` (16 tables, earlier snapshot, do not cite it for all 25) · "
          "GitHub `REEWII-hub/reewii-open-data` (one tag per release) · PyPI `reewii-open-data`.")
AG_NEW = ("Other permanent handles: figshare `10.6084/m9.figshare.35336998` (16 tables, earlier snapshot, do not cite it for "
          "all 25) · GitHub `REEWII-hub/reewii-open-data` (one tag per release) · PyPI `reewii-open-data`.\n\n"
          "A Harvard Dataverse deposit made in December 2026 (`10.7910/DVN/QESCI5`) was withdrawn at the repository's "
          "request: this content type is not supported there. The identifier does not resolve to a supported deposit, so "
          "do not cite it — the Zenodo concept DOI above is the citable record.")
AG_TAIL_OLD = "plus the permanent identifiers (Zenodo, figshare DOI, Harvard Dataverse DOI, PyPI)."
AG_TAIL_NEW = "plus the permanent identifiers (Zenodo, figshare DOI, PyPI)."
ag_new = ag.replace(AG_OLD, AG_NEW).replace(AG_TAIL_OLD, AG_TAIL_NEW)
print("=== AGENTS: 'dataverse' %d -> %d | changed=%s"
      % (ag.lower().count("dataverse"), ag_new.lower().count("dataverse"), ag_new != ag))

if MODE == "apply":
    MUT = '''mutation u($id: ID!, $page: PageUpdateInput!) { pageUpdate(id: $id, page: $page) {
      page { handle } userErrors { field message } } }'''
    for h, pid, old, new in ops:
        r = gql(MUT, {"id": pid, "page": {"body": new}})["pageUpdate"]
        print("  page %-24s %s" % (h, "OK" if not r["userErrors"] else r["userErrors"]))
    if sa_new != sameas:
        put_asset("snippets/rw-sameas-sources.liquid", sa_new)
        print("  snippet uploaded")
    if ag_new != ag:
        put_asset("templates/agents.md.liquid", ag_new)
        print("  agents.md uploaded")
