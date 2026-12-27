# -*- coding: utf-8 -*-
"""Add a 'how to cite' line to every open-data page, and clean the cite page description."""
import io, json, re, urllib.request, urllib.parse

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


LINE = ('<p class="rw-d-byline" style="margin-top:-6px">'
        '<a href="/pages/cite-reewii-open-data"><strong>How to cite this dataset</strong></a> '
        '&mdash; plain text, BibTeX, APA / MLA / Chicago, plus the stable row ids to quote.</p>')

pages = json.load(io.open(BASE + r"\dist\pages_index.json", encoding="utf-8"))
targets = [p for p in pages if p["tpl"] in ("furniture-data", "open-data")]
print("targets:", len(targets))

Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle body } } }"""
UP = """mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ handle }
      userErrors{ field message } } }"""

rollback, done, skipped, failed = {}, [], [], []
for p in targets:
    node = next((n for n in gql(Q, {"q": "handle:" + p["handle"]})["data"]["pages"]["nodes"]
                 if n["handle"] == p["handle"]), None)
    if not node:
        failed.append((p["handle"], "not found"))
        continue
    body = node["body"]
    rollback[p["handle"]] = len(body)
    if "cite-reewii-open-data" in body and LINE in body:
        skipped.append(p["handle"])
        continue
    m = re.search(r'<p class="rw-d-byline">.*?</p>', body, re.S)
    if m:
        new = body[:m.end()] + "\n" + LINE + body[m.end():]
    else:
        m = re.search(r'</h1>', body)
        if not m:
            failed.append((p["handle"], "no h1"))
            continue
        new = body[:m.end()] + "\n" + LINE + body[m.end():]
    r = gql(UP, {"id": node["id"], "page": {"body": new}})
    ue = r["data"]["pageUpdate"]["userErrors"]
    if ue:
        failed.append((p["handle"], ue))
    else:
        done.append(p["handle"])

print("updated:", len(done), "skipped:", len(skipped), "failed:", failed)
json.dump({"updated": done, "skipped": skipped, "failed": failed},
          io.open(BASE + r"\dist\cite_link_apply.json", "w", encoding="utf-8"), indent=1)

# readback
bad = []
for h in done:
    node = next(n for n in gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"] if n["handle"] == h)
    if LINE not in node["body"]:
        bad.append(h)
print("readback mismatches:", bad)

# clean cite page description (drop the apostrophe that double-escapes)
CP = next(n for n in gql(Q, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
          if n["handle"] == "cite-reewii-open-data")
MUT = """mutation($mf:[MetafieldsSetInput!]!){ metafieldsSet(metafields:$mf){ metafields{ key value }
        userErrors{ field message } } }"""
r = gql(MUT, {"mf": [{"ownerId": CP["id"], "namespace": "global", "key": "description_tag",
                      "type": "single_line_text_field",
                      "value": ("How to cite the ReeWii furniture dimension datasets: plain text, BibTeX, "
                                "APA, MLA and Chicago, stable row ids, version 1.0.0, CC BY 4.0.")}]})
print("desc fix:", r["data"]["metafieldsSet"]["userErrors"] or
      r["data"]["metafieldsSet"]["metafields"])
