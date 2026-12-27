# -*- coding: utf-8 -*-
"""Cross-link the two clearance decision pages (both were orphan-prone for crawlers)."""
import io, json, urllib.parse, urllib.request, time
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
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:600])
    return r["data"]


APT, ADA = "173693763878", "173693796646"
APT_PARA = ('<p>ADA clearance and design guideline figures disagree in a few places. '
            'The <a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline comparison</a> '
            'lines them up, alongside the source for each number.</p>')
ADA_PARA = ('<p>For the same numbers applied room by room, floor plan by floor plan, see the '
            '<a href="/pages/apartment-furniture-clearance-chart">apartment furniture clearance chart</a> '
            'for studios, one-bed and two-bed layouts.</p>')

for pid, para, handle in ((APT, APT_PARA, "apartment-furniture-clearance-chart"),
                          (ADA, ADA_PARA, "ada-vs-design-guideline-clearance")):
    d = gql('{ page(id: "gid://shopify/Page/%s") { id handle title body } }' % pid)["page"]
    body = d["body"] or ""
    io.open("dist/shopify-backup/page-%s-before-crosslink.html.bak" % handle, "w", encoding="utf-8").write(body)
    target = "ada-vs-design-guideline-clearance" if pid == APT else "apartment-furniture-clearance-chart"
    if target in body:
        print("SKIP already linked:", handle)
        continue
    new = body.rstrip() + "\n" + para
    r = gql("""mutation($id: ID!, $page: PageUpdateInput!) {
                 pageUpdate(id: $id, page: $page) { page { handle } userErrors { field message } } }""",
            {"id": "gid://shopify/Page/%s" % pid, "page": {"body": new}})["pageUpdate"]
    print("%-42s %d -> %d chars  userErrors=%s" % (handle, len(body), len(new), r["userErrors"]))
    time.sleep(2)
