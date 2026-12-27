# -*- coding: utf-8 -*-
"""把照明 5 个答案块的 note 换成 DOI 口径（v2.4.0 已发布），并检视/修正数据页的 DOI 说明。
用法：python finalize_lighting_doi.py inspect | apply"""
import io, json, re, sys, urllib.parse, urllib.request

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
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


HANDLES = ["lighting", "shop-lighting", "wall-lights", "spotlights", "picture-display-lighting"]
NOTE = ("Inches unless stated, cm in brackets. Source: ReeWii Open Data, lighting-placement.csv (12 rows compiled "
        "from published manufacturer and contractor guidance, v2.4.0, concept DOI 10.5281/zenodo.25243603), "
        "table page /pages/lighting-placement; verified 2026-12-20.")

mode = sys.argv[1] if len(sys.argv) > 1 else "inspect"

if mode in ("inspect", "apply"):
    q = '{ collections(first: 20, query: %s) { nodes { id handle metafield(namespace: "custom", key: "answer_note") { value } } } }' % json.dumps(
        " OR ".join("handle:%s" % h for h in HANDLES))
    nodes = gql(q)["collections"]["nodes"]
    print("collections found:", len(nodes))
    for n in nodes:
        print("  %-28s %s" % (n["handle"], "DOI" if "zenodo" in ((n["metafield"] or {}).get("value") or "") else "guidance"))
    if mode == "apply":
        mf = [{"ownerId": n["id"], "namespace": "custom", "key": "answer_note",
               "type": "multi_line_text_field", "value": NOTE} for n in nodes]
        r = gql("""mutation($m: [MetafieldsSetInput!]!) {
                     metafieldsSet(metafields: $m) { metafields { key } userErrors { field message } } }""", {"m": mf})
        print("userErrors:", r["metafieldsSet"]["userErrors"], "notes written:", len(r["metafieldsSet"]["metafields"]))

# 数据页
pg = gql('{ pages(first: 5, query: "handle:lighting-placement") { nodes { id handle title body } } }')["pages"]["nodes"]
if not pg:
    print("page not found")
    raise SystemExit
p = pg[0]
body = p["body"]
print("\npage", p["handle"], "|", len(body), "chars")
for kw in ["DOI", "deposit", "not part", "ReeWii's own", "compiled"]:
    for m in re.finditer(kw, body, re.I):
        s = max(0, m.start() - 220)
        print("\n[%s] ...%s..." % (kw, re.sub(r"<[^>]+>", " ", body[s:m.end() + 260]).strip()))
        break

if mode == "apply":
    # 该句原为“不属于 DOI 存款”的免责语，现 v2.4.0 已并入存款，改成 DOI 引用
    old = "They are not ReeWii measurements and are not part of the ReeWii Open Data DOI deposit."
    new = ("They are not ReeWii measurements. The compiled table is deposited as part of ReeWii Open Data v2.4.0 "
           "(25 tables, 287 rows) under CC BY 4.0, concept DOI "
           "<a href=\"https://doi.org/10.5281/zenodo.25243603\">10.5281/zenodo.25243603</a>; cite that DOI when you "
           "reuse a number.")
    if old in body:
        body2 = body.replace(old, new, 1)
        r = gql("""mutation($id: ID!, $p: PageUpdateInput!) { pageUpdate(id: $id, page: $p) { page { id handle } userErrors { field message } } }""",
                {"id": p["id"], "p": {"body": body2}})
        print("\npageUpdate:", r["pageUpdate"]["userErrors"] or "ok", "| new len", len(body2))
    else:
        print("\n免责句未匹配，需人工确认")
