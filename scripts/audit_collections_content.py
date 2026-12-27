# -*- coding: utf-8 -*-
"""Audit collection pages: description length, product count, SEO fields, menu exposure.

  python audit_collections_content.py
out: dist/collection-content.json
"""
import http.client, io, json, os, re, ssl, time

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
    pageInfo{ hasNextPage endCursor }
    nodes{
      id handle title
      productsCount{ count }
      descriptionHtml
      updatedAt
      seo{ title description }
      image{ url }
      ruleSet{ appliedDisjunctively rules{ column relation condition } }
    }
  }
}"""

TAG = re.compile(r"<[^>]+>")


def plain(h):
    s = TAG.sub(r" ", h or "")
    return re.sub(r"\s+", " ", s).strip()


rows, cur, page = [], None, 0
while True:
    d = gql(Q, {"c": cur})
    conn = d["data"]["collections"]
    for n in conn["nodes"]:
        rows.append({
            "id": n["id"].split("/")[-1], "handle": n["handle"], "title": n["title"],
            "count": n["productsCount"]["count"],
            "desc_chars": len(plain(n["descriptionHtml"])),
            "has_html": 1 if (n["descriptionHtml"] or "").strip() else 0,
            "seo_title": (n["seo"] or {}).get("title") or "",
            "seo_desc": (n["seo"] or {}).get("description") or "",
            "updated": (n["updatedAt"] or "")[:10],
            "smart": 1 if n["ruleSet"] else 0,
        })
    page += 1
    if not conn["pageInfo"]["hasNextPage"]:
        break
    cur = conn["pageInfo"]["endCursor"]
    time.sleep(0.05)

json.dump(rows, io.open(os.path.join(ROOT, "reewii-open-data", "dist", "collection-content.json"),
                        "w", encoding="utf-8"), ensure_ascii=False, indent=1)

empty = [r for r in rows if r["desc_chars"] == 0]
thin = [r for r in rows if 0 < r["desc_chars"] < 300]
ok = [r for r in rows if r["desc_chars"] >= 300]
print("collections total:", len(rows))
print("  空描述:", len(empty))
print("  <300 字符:", len(thin))
print("  >=300:", len(ok))
print("  智能集合:", sum(r["smart"] for r in rows))
print("  无 SEO 描述:", sum(1 for r in rows if not r["seo_desc"]))
print("\n空描述且商品数 >= 20 的集合（优先）:")
for r in sorted([x for x in empty if x["count"] >= 20], key=lambda x: -x["count"])[:25]:
    print("  %-4d %s" % (r["count"], r["handle"]))
