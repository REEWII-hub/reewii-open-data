# -*- coding: utf-8 -*-
"""Fetch several theme files and grep for a keyword, printing first hit context."""
import io, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _shop_api import ENV, token

TH = ENV["SHOPIFY_THEME_ID"]
TOK = token(ENV["SHOPIFY_THEME_CLIENT_ID"], ENV["SHOPIFY_THEME_CLIENT_SECRET"])
URL = "https://%s/admin/api/%s/graphql.json" % (ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"])

q = """
query($filenames: [String!]!) { theme(id: "%s") { files(filenames: $filenames) { nodes { filename body { ... on OnlineStoreThemeFileBodyText { content } } } } } }
""" % TH


def fetch(names):
    p = json.dumps({"query": q, "variables": {"filenames": names}}).encode()
    req = urllib.request.Request(URL, data=p, headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(str(r["errors"])[:400])
    out = {}
    for f in r["data"]["theme"]["files"]["nodes"]:
        out[f["filename"]] = f["body"]["content"]
    return out


kw = sys.argv[1]
files = fetch(sys.argv[2:])
for name, body in files.items():
    hits = [i for i in range(len(body)) if body.startswith(kw, i)]
    print("%s len=%d hits=%d" % (name, len(body), len(hits)))
    for i in hits[:4]:
        print("   ...", body[max(0, i - 160):i + 120].replace("\n", " "))
