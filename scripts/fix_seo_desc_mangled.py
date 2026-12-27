# -*- coding: utf-8 -*-
"""Replace the mangled auto meta descriptions, then report titles over 60 characters."""
import http.client, io, json, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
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


FIX = {
 "mid-century-modern-entryway-furniture": "Shop mid-century modern entryway furniture at ReeWii: consoles, benches and storage with clean lines and tapered legs. Free US shipping and easy returns.",
 "baking-beaters": "Shop baking beaters and hand mixers at ReeWii, including electric and rotary whisks for eggs, batter and cream. Free US shipping and easy returns.",
 "appliance-cooktops-ovens": "Shop countertop cooktops and ovens at ReeWii: pizza ovens, slow cooker roasters, waffle makers and sandwich presses. Free US shipping and easy returns.",
 "appliance-mixers-grinders": "Shop stand mixers and grinder attachments at ReeWii, including tilt-head mixers, flex-edge beaters and food grinders. Free US shipping and easy returns.",
 "appliance-juicers-ice-makers": "Shop juicers and ice makers at ReeWii: countertop ice machines, fruit presses and ice cream makers for the kitchen. Free US shipping and easy returns.",
 "pastry-tools-beaters": "Shop pastry tools and beaters at ReeWii, including rotary egg beaters, whisks and mixer attachments. Free US shipping and easy returns.",
 "outdoor": "Shop outdoor furniture and patio decor at ReeWii - 1,500+ pieces for porch, patio and yard, from carts to seating. Free US shipping and easy returns.",
}

ok = err = 0
for h, desc in FIX.items():
    r = gql("""query($h:String!){ collectionByHandle(handle:$h){ id seo{title} } }""", {"h": h})
    c = (r.get("data") or {}).get("collectionByHandle")
    if not c:
        print("MISSING", h); err += 1; continue
    res = gql("""mutation($m:[MetafieldsSetInput!]!){
      metafieldsSet(metafields:$m){ metafields{key value} userErrors{field message} } }""",
              {"m": [{"ownerId": c["id"], "namespace": "global", "key": "description_tag",
                      "type": "single_line_text_field", "value": desc}]})
    bad = res.get("data", {}).get("metafieldsSet", {}).get("userErrors")
    if bad:
        print("  FAIL", h, bad); err += 1
    else:
        print("  ok %-34s %d chars" % (h, len(desc))); ok += 1
print("desc fixed:", ok, "errors:", err)

# title length report
Q = """query($c:String){ collections(first:250, after:$c){
  pageInfo{hasNextPage endCursor} nodes{ handle title seo{title} } } }"""
cur, longs = None, []
while True:
    r = gql(Q, {"c": cur})
    d = r["data"]["collections"]
    for n in d["nodes"]:
        t = (n["seo"]["title"] or "").strip()
        if t and len(t) > 60:
            longs.append((n["handle"], len(t), t))
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("\ntitles over 60 chars:", len(longs))
for h, ln, t in longs:
    print("  %-36s %3d  %s" % (h, ln, t))
