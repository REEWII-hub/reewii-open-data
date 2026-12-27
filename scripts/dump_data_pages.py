# -*- coding: utf-8 -*-
"""Dump the visible head of each data page body so answer blocks can be grounded."""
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
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r


HANDLES = ["open-data", "closet-depth-sizes", "furniture-clearance-dimensions", "mattress-sizes",
           "sofa-sizes", "dining-table-sizes", "rug-sizes"]
Q = """query($q:String!){ pages(first:5, query:$q){ nodes{ id handle title body
 ab: metafield(namespace:"custom", key:"answer_block"){ value } } } }"""

def plain(s):
    s = re.sub(r"<style.*?</style>", " ", s, flags=re.S)
    s = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    s = s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"')
    return re.sub(r"\s+", " ", s).strip()

dump = {}
for h in HANDLES:
    nodes = gql(Q, {"q": "handle:" + h})["data"]["pages"]["nodes"]
    p = next((n for n in nodes if n["handle"] == h), None)
    if not p:
        print("MISSING", h); continue
    t = plain(p["body"])
    dump[h] = {"id": p["id"], "title": p["title"], "body_len": len(p["body"]),
               "has_block": bool(p["ab"]), "text": t}
    print("== %-32s body=%d  text=%d  block=%s" % (h, len(p["body"]), len(t), bool(p["ab"])))
    print("   ", t[:700])
    print()

io.open(BASE + r"\dist\data_pages_text.json", "w", encoding="utf-8").write(
    json.dumps({k: {"id": v["id"], "title": v["title"], "body_len": v["body_len"],
                    "has_block": v["has_block"], "text": v["text"][:4000]} for k, v in dump.items()},
               ensure_ascii=False, indent=1))
