# -*- coding: utf-8 -*-
"""Read-only audit of the remaining thin collections: dominant product type + duplicate products."""
import http.client, collections, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API, headers=H,
              body=json.dumps({"query": q, "variables": v}))
    return json.loads(C.getresponse().read().decode())


done = {p["handle"] for p in json.loads(io.open(OUT + r"\thin_collection_copy_plan.json",
                                                encoding="utf-8").read())}
missing = json.loads(io.open(OUT + r"\collections_missing_desc.json", encoding="utf-8").read())
todo = [c for c in missing if c["handle"] not in done]

Q = """query($h:String!){ collectionByHandle(handle:$h){ id title descriptionHtml
  productsCount{count}
  products(first:24){ nodes{ title productType } } } }"""

rows, dup_total = [], 0
for c in todo:
    r = gql(Q, {"h": c["handle"]})
    cc = (r.get("data") or {}).get("collectionByHandle")
    if not cc:
        continue
    titles = [p["title"] for p in cc["products"]["nodes"]]
    types = [p["productType"] or "(none)" for p in cc["products"]["nodes"]]
    cnt = collections.Counter(types).most_common(3)
    dup = len(titles) - len(set(titles))
    dup_total += dup
    rows.append({"handle": c["handle"], "title": cc["title"], "n": cc["productsCount"]["count"],
                 "desc_len": len(cc["descriptionHtml"] or ""), "top_types": cnt,
                 "dup_in_sample": dup, "samples": titles[:5]})

rows.sort(key=lambda r: -r["n"])
io.open(OUT + r"\thin_collections_remaining.json", "w", encoding="utf-8").write(
    json.dumps(rows, ensure_ascii=False, indent=1))

print("remaining thin collections:", len(rows), "| duplicate titles inside sampled 24:", dup_total)
for r in rows[:40]:
    t = ", ".join("%s:%d" % (k, v) for k, v in r["top_types"])
    print("%-34s n=%-5d %-58s | %s" % (r["handle"], r["n"], t[:58], r["samples"][0][:44] if r["samples"] else ""))
