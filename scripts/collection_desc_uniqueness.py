# -*- coding: utf-8 -*-
"""Are the 775 non-empty collection descriptions actually unique, or one template
repeated? Hashes the plain text of every collection description.

  python collection_desc_uniqueness.py
"""
import hashlib, io, json, os, re, collections

DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
rows = json.load(io.open(os.path.join(DIST, "collection-content.json"), encoding="utf-8"))

# re-fetch raw html? we only stored char counts -> rebuild from the API is expensive.
# instead: derive from a fresh pull of descriptionHtml in one pass.
import http.client, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
HOST = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=90); C.set_tunnel(HOST, 443)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
TOK = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
PATH = "/admin/api/%s/graphql.json" % API


def gql(q, v):
    C.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(C.getresponse().read().decode())


Q = """query($c:String){
  collections(first:100, after:$c, sortKey:ID){
    pageInfo{hasNextPage endCursor}
    nodes{ handle descriptionHtml productsCount{count} }
  }
}"""
TAG = re.compile(r"<[^>]+>")
hashes, sample, cur = {}, {}, None
while True:
    d = gql(Q, {"c": cur})
    conn = d["data"]["collections"]
    for n in conn["nodes"]:
        t = re.sub(r"\s+", " ", TAG.sub(r" ", n["descriptionHtml"] or "")).strip()
        if not t:
            continue
        h = hashlib.md5(t.encode()).hexdigest()[:12]
        hashes.setdefault(h, []).append((n["handle"], n["productsCount"]["count"]))
        sample.setdefault(h, t)
    if not conn["pageInfo"]["hasNextPage"]:
        break
    cur = conn["pageInfo"]["endCursor"]
    time.sleep(0.05)

total = sum(len(v) for v in hashes.values())
dups = {h: v for h, v in hashes.items() if len(v) > 1}
print("collections with text: %d, unique texts: %d" % (total, len(hashes)))
print("texts used by >1 collection: %d, covering %d collections (%.0f%%)"
      % (len(dups), sum(len(v) for v in dups.values()),
         100.0 * sum(len(v) for v in dups.values()) / max(1, total)))
print("\nlargest repeated texts:")
for h, v in sorted(dups.items(), key=lambda x: -len(x[1]))[:8]:
    print("  x%-3d  %s" % (len(v), sample[h][:150]))
    print("        ->", ", ".join(x[0] for x in v[:6]))
short = {h: v for h, v in dups.items() if len(sample[h]) < 200}
print("\nrepeat groups whose text is <200 chars (worst kind): %d groups, %d collections"
      % (len(short), sum(len(v) for v in short.values())))

json.dump({"unique": len(hashes), "total": total,
           "dup_groups": [{"text": sample[h][:400], "handles": [x[0] for x in v]} for h, v in
                          sorted(dups.items(), key=lambda x: -len(x[1]))[:40]]},
          io.open(os.path.join(DIST, "collection-desc-dup.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
