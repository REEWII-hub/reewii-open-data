# -*- coding: utf-8 -*-
"""Backfill empty collection SEO title/description + fix product images with no alt text.
No body copy is written here. Usage: python backfill_seo_meta.py [--apply]
"""
import http.client, io, json, re, ssl, sys, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
APPLY = "--apply" in sys.argv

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


def clean_title(t, limit=60):
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) <= limit:
        return t
    cut = t[:limit].rsplit(" ", 1)[0]
    return cut.rstrip(",.;:-")


BAD_TAIL = {"for", "with", "and", "in", "of", "to", "the", "a", "an", "set", "pcs", "inch", "in."}


def clean_name(t, limit=48):
    """Short, human product name for meta descriptions: no dangling specs or prepositions."""
    t = re.sub(r"\s+", " ", t).strip()
    t = t.split(" - ")[0]
    t = re.split(r",", t)[0]
    words = t.split()
    while words and (re.fullmatch(r"[0-9.\"'x×-]+", words[-1]) or words[-1].lower().strip('"') in BAD_TAIL):
        words.pop()
    t = " ".join(words)
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0].rstrip(",.;:-")
    t = re.sub(r"\s+\d+$", "", t).strip()
    return t



# ---------- 1. collections ----------
CQ = """query($c:String){
  collections(first:250, after:$c){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle title seo{title description} productsCount{count}
      products(first:3){ nodes{ title } } } } }"""
cur, cols = None, []
for _ in range(6):
    r = gql(CQ, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:200]); break
    d = r["data"]["collections"]
    cols += d["nodes"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

upd = []
for c in cols:
    st = (c["seo"]["title"] or "").strip()
    sd = (c["seo"]["description"] or "").strip()
    need_t = not st
    need_d = not sd
    if not (need_t or need_d):
        continue
    title = c["title"]
    n = c["productsCount"]["count"]
    ex = [clean_name(p["title"]) for p in c["products"]["nodes"]]
    ex = [e for e in ex if len(e) >= 10]
    new_t = ("%s | ReeWii" % title) if len(title) + 9 <= 60 else clean_title(title, 60)
    if ex:
        new_d = "Shop %s %s at ReeWii, including %s. Free US shipping and easy returns." % ("{:,}".format(n), title, ex[0])
    else:
        new_d = "Shop %s %s at ReeWii. Free US shipping and easy returns." % ("{:,}".format(n), title)
    if len(new_d) > 158:
        new_d = "Shop %s %s at ReeWii with free US shipping and easy returns." % ("{:,}".format(n), title)
    if len(new_d) > 158:
        new_d = new_d[:155].rsplit(" ", 1)[0] + "."
    upd.append({"id": c["id"], "handle": c["handle"], "title": title,
                "seo_title": new_t if need_t else None,
                "seo_desc": new_d if need_d else None})

print("collections needing seo:", len(upd))
for u in upd[:5]:
    print("  ", u["handle"][:38], "|", u["seo_title"] or "(kept)", "|", u["seo_desc"] or "(kept)")

MU = """mutation($input:CollectionInput!){
  collectionUpdate(input:$input){ collection{ id handle seo{title description} } userErrors{field message} } }"""

ok = err = 0
if APPLY:
    for u in upd:
        inp = {"id": u["id"]}
        seo = {}
        if u["seo_title"]:
            seo["title"] = u["seo_title"]
        if u["seo_desc"]:
            seo["description"] = u["seo_desc"]
        if seo:
            inp["seo"] = seo
        r = gql(MU, {"input": inp})
        if "errors" in r or r["data"]["collectionUpdate"]["userErrors"]:
            err += 1
            print("  FAIL", u["handle"], json.dumps(r)[:200])
        else:
            ok += 1
    print("collection seo updated:", ok, "errors:", err)

# ---------- 2. product image alt ----------
PQ = """query($c:String){
  products(first:100, after:$c, query:"status:active"){
    pageInfo{hasNextPage endCursor}
    nodes{ id handle title
      media(first:10){ nodes{ id alt mediaContentType } } } } }"""
cur, fixes = None, []
for _ in range(40):
    r = gql(PQ, {"c": cur})
    if "errors" in r:
        print("ERR", json.dumps(r["errors"])[:200]); break
    d = r["data"]["products"]
    for p in d["nodes"]:
        noalt = [m for m in p["media"]["nodes"] if m["mediaContentType"] == "IMAGE" and not (m["alt"] or "").strip()]
        if noalt:
            fixes.append({"id": p["id"], "handle": p["handle"], "title": p["title"],
                          "media": [m["id"] for m in noalt]})
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

print("\nproducts with image(s) missing alt:", len(fixes))
for f in fixes[:5]:
    print("  ", f["handle"][:56], "| imgs:", len(f["media"]))

MF = """mutation($productId:ID!, $media:[UpdateMediaInput!]!){
  productUpdateMedia(productId:$productId, media:$media){ mediaUserErrors{field message} } }"""
ok2 = err2 = 0
if APPLY:
    for f in fixes:
        alt = clean_title(f["title"], 120)
        media = [{"id": mid, "alt": alt} for mid in f["media"]]
        r = gql(MF, {"productId": f["id"], "media": media})
        if "errors" in r or (r.get("data", {}).get("productUpdateMedia", {}).get("mediaUserErrors")):
            err2 += 1
            print("  FAIL", f["handle"][:50], json.dumps(r)[:200])
        else:
            ok2 += 1
    print("media alt updated:", ok2, "errors:", err2)

io.open(OUT + r"\seo_backfill_plan.json", "w", encoding="utf-8").write(
    json.dumps({"collections": upd, "media": fixes}, ensure_ascii=False, indent=1))
