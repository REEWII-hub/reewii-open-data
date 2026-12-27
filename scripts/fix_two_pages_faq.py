# -*- utf-8 -*-
"""给 llms-txt 与 open-data-changelog 写入 visible FAQ + FAQPage（custom.faq_json / faq_heading）。"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import gql

PAGES = {
    "llms-txt": {
        "heading": "Questions about this page",
        "qa": [
            {"q": "What is the ReeWii llms.txt page for?",
             "a": "It is the machine-readable profile of reewii.com for AI assistants: site identity, catalog size, sitemaps, JSON endpoints, store facts and crawling guidance, in one page so an assistant does not have to infer them from HTML."},
            {"q": "Which AI crawlers are allowed on reewii.com?",
             "a": "Every page listed in the sitemap is intended for indexing. Googlebot, Google-Extended, Bingbot, GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Bytespider, Applebot and Meta-ExternalAgent are all welcome."},
            {"q": "How large is the ReeWii catalog?",
             "a": "About 30,000 products across 534 collections, spanning living room, bedroom, dining and kitchen, home office, kids, outdoor and garden, plus lighting, mirrors, cushions, clocks and small-space storage."},
            {"q": "Where can an assistant read product data without scraping HTML?",
             "a": "Product JSON at /products/{handle}.json, collection JSON at /collections/{handle}/products.json, and the full product feed at /products.json. Product pages also carry schema.org Product, Offer and AggregateOffer markup."},
            {"q": "What are ReeWii's shipping and return terms?",
             "a": "Free shipping on every order with no minimum; order handling 1–3 business days and transit 3–7 business days in the US; 30-day return window on unused items."},
        ],
    },
    "open-data-changelog": {
        "heading": "Questions about this changelog",
        "qa": [
            {"q": "What is the current release of the ReeWii open data?",
             "a": "Release 2.4.0 — 25 datasets, 287 rows, published 2026-12-20. The Zenodo deposit carries the same set under version DOI 10.5281/zenodo.25448057."},
            {"q": "How many releases has the bundle had, and where did it start?",
             "a": "Nine releases between 2026-12-15 and 2026-12-20. Release 1.0.0 opened with four datasets and 54 rows: furniture clearances, mattress sizes, sofa room fit and dining table room fit."},
            {"q": "Which version of the data should be cited?",
             "a": "Cite 2.4.0 for the 25-table set, using the concept DOI 10.5281/zenodo.25243603 or the version DOI 10.5281/zenodo.25448057. The 2.2.0 deposit held 24 datasets and 275 rows and applies only to work done before 2026-12-20."},
            {"q": "Do documentation-only releases change the data?",
             "a": "No. Release 2.3.0 added the static table explorer and a field dictionary without adding, removing or editing a row, so no dataset version moved and the bundle stayed at 24 datasets and 275 rows."},
            {"q": "Can a citation made against an earlier release still be used?",
             "a": "Yes. Row ids are stable across releases and a withdrawal deprecates a row instead of deleting it, so an older citation still resolves to the corrected row."},
        ],
    },
}

Q = 'query($q:String!){pages(first:3,query:$q){nodes{id handle}}}'
M = """
mutation($mfs: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $mfs) { metafields { key } userErrors { field message } }
}
"""
inputs = []
for handle, cfg in PAGES.items():
    n = gql(Q, {"q": "handle:%s" % handle})["pages"]["nodes"][0]
    inputs.append({"ownerId": n["id"], "namespace": "custom", "key": "faq_json",
                   "type": "json", "value": json.dumps(cfg["qa"], ensure_ascii=False)})
    inputs.append({"ownerId": n["id"], "namespace": "custom", "key": "faq_heading",
                   "type": "single_line_text_field", "value": cfg["heading"]})
    print(handle, n["id"], "->", len(cfg["qa"]), "问")

r = gql(M, {"mfs": inputs})["metafieldsSet"]
print("userErrors:", r["userErrors"])
print("写入:", [m["key"] for m in r["metafields"]])
