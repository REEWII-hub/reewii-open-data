# -*- coding: utf-8 -*-
"""Add a 5-item FAQ (+FAQPage schema) to the cite page."""
import io, json, urllib.request, urllib.parse, time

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


QA = [
    ("Can I use these numbers commercially?",
     "Yes. Everything on this site is CC BY 4.0: use it in guides, product pages, tools or ads, "
     "including commercially. The only obligation is attribution — name ReeWii and link the page the number came from."),
    ("Do I have to cite the DOI, or is a URL enough?",
     "A URL is enough for a live article, as long as you name the dataset and the version. Use a DOI "
     "(10.5281/zenodo.25243603) when the citation has to survive a redesign of the site — that is what a DOI is for."),
    ("What if the number changes after I publish?",
     "Row ids do not move. A correction edits the row, bumps that dataset's version and is logged in the "
     "release history, so a citation made against an earlier version still points at the same row and can be "
     "checked against what it said."),
    ("Can I quote one number without the whole table?",
     "Yes, and it is the better way to use the data: quote the value, the row id (for example M04 or C12), "
     "the dataset name and the version. The row id is what makes a single number checkable."),
    ("Are the clearance figures code or rules of thumb?",
     "Both, and every row says which. Rows tagged code quote an accessibility or building requirement; rows "
     "tagged editorial are ReeWii constants for comfortable use (walkway width, chair pull-out, edge per "
     "diner) and are not regulation. Do not present an editorial constant as code."),
]

faq_html = ['<h2>Questions people ask before citing</h2>']
faq_json = []
for q, a in QA:
    faq_html.append('<h3>%s</h3>\n<p>%s</p>' % (q, a))
    faq_json.append({"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}})

schema = {"@context": "https://schema.org", "@type": "FAQPage",
          "@id": "https://reewii.com/pages/cite-reewii-open-data#faq",
          "mainEntity": faq_json, "inLanguage": "en-US",
          "isPartOf": {"@type": "WebPage", "@id": "https://reewii.com/pages/cite-reewii-open-data"}}

block = "\n".join(faq_html) + "\n" + '<script type="application/ld+json">\n' \
        + json.dumps(schema, ensure_ascii=False, indent=1) + "\n</script>\n"

Q = """query($q:String!){ pages(first:3, query:$q){ nodes{ id handle body } } }"""
node = next(n for n in gql(Q, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
            if n["handle"] == "cite-reewii-open-data")
body = node["body"]
if "Questions people ask before citing" in body:
    print("FAQ already present, skip")
else:
    anchor = "<h2>Permanent identifiers</h2>"
    i = body.find(anchor)
    assert i > 0, "anchor missing"
    body = body[:i] + block + body[i:]
    UP = """mutation($id:ID!, $page:PageUpdateInput!){ pageUpdate(id:$id, page:$page){ page{ handle }
          userErrors{ field message } } }"""
    r = gql(UP, {"id": node["id"], "page": {"body": body}})
    print("pageUpdate:", r["data"]["pageUpdate"]["userErrors"] or "OK", "| size", len(body))
    time.sleep(1)
    chk = next(n for n in gql(Q, {"q": "handle:cite-reewii-open-data"})["data"]["pages"]["nodes"]
               if n["handle"] == "cite-reewii-open-data")["body"]
    print("readback: faq words", chk.count("<h3>"), "| schema present",
          '"@type": "FAQPage"' in chk, "| questions in schema", chk.count('"Question"'))
