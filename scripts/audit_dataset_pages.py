# -*- coding: utf-8 -*-
"""Audit version/cite signals on every dataset page."""
import io, json, re, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
IDX = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\pages_index.json"


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"], "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    return json.loads(urllib.request.urlopen(req, timeout=90).read())


idx = json.load(io.open(IDX, encoding="utf-8"))
targets = [p for p in idx if p["has_doi"] and p["chars"] < 70000]
print("targets:", len(targets))
print("%-34s %6s %-7s %-5s %-5s %-4s %-4s %s" % ("handle", "chars", "CiteAs", "conc", "ver23", "cl", "ds", "id"))
for p in sorted(targets, key=lambda x: -x["chars"]):
    b = gql('query($id: ID!){ page(id:$id){ body } }', {"id": p["id"]})["data"]["page"]["body"]
    p["body"] = b
    print("%-34s %6d %-7s %-5s %-5s %-4s %-4s %s" % (
        p["handle"], len(b), "Cite as" in b, "25243603" in b, "v2.3.0" in b,
        'id="current-release"' in b, '"@type":"Dataset"' in b, p["id"].split("/")[-1]))
json.dump({p["handle"]: p["body"] for p in targets},
          io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\dataset_pages_raw.json", "w", encoding="utf-8"),
          ensure_ascii=False)
