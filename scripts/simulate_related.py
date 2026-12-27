# -*- coding: utf-8 -*-
"""Simulate the live related-collections logic against all collections to measure how
many links each page actually gets, and how many get too few."""
import http.client, io, json, ssl, collections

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
Q = """query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ handle productsCount{count} } } }"""
rows, cur = {}, None
while True:
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": Q, "variables": {"c": cur}}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())["data"]["collections"]
    for n in d["nodes"]:
        rows[n["handle"]] = n["productsCount"]["count"]
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
io.open(ROOT + r"\reewii-open-data\dist\collections.json", "w", encoding="utf-8").write(
    json.dumps(rows, ensure_ascii=False, indent=1))
print("collections:", len(rows))

STYLE_KEYS = ["french-country", "shabby-chic", "mid-century", "scandinavian", "contemporary",
              "traditional", "minimalist", "industrial", "farmhouse", "japandi", "modern",
              "rustic", "boho", "glam"]
STYLE_PREF = {"mid-century": "mid-century-modern"}
ROOMS = ["bathroom-furniture", "bedroom-furniture", "dining-room-furniture", "entryway-furniture",
         "home-office-furniture", "kitchen-furniture", "living-room-furniture",
         "outdoor-furniture", "small-space-furniture"]
CORE = ["furniture", "bedroom", "living-room", "dining-room", "office", "outdoor", "decor",
        "lighting", "seating", "storage"]
FALL = ["fall-decor", "fall-decor-under-20", "fall-decor-20-50", "fall-living-room",
        "fall-front-door", "fall-flameless-candles", "fall-throw-pillow-covers", "fall-wreaths",
        "fall-dried-plants", "dried-flowers"]
HOLIDAY = ["holiday", "holiday-gifts", "christmas", "new-year-2027", "seasonal-and-holiday-d-cor"]


def style_of(h):
    for k in STYLE_KEYS:
        if h == k or h.startswith(k + "-"):
            return k, STYLE_PREF.get(k, k)
    return None, None


cov = collections.Counter()
few = []
for h, n in rows.items():
    style, pref = style_of(h)
    links = []
    if style:
        hub = pref + "-home-furniture"
        if h != hub and rows.get(hub, 0) > 0:
            links.append(hub)
        rest = "" if h == pref else h[len(pref) + 1:]
        for r in ROOMS:
            cand = pref + "-" + r
            if cand != h and rows.get(cand, 0) > 5 and len(links) < 4:
                links.append(cand)
        if rest and rest != "home-furniture":
            for p2 in [STYLE_PREF.get(k, k) for k in STYLE_KEYS]:
                cand2 = p2 + "-" + rest
                if p2 != pref and rows.get(cand2, 0) > 5 and len(links) < 8:
                    links.append(cand2)
    else:
        fam = []
        if "fall" in h or "autumn" in h:
            fam = FALL
        elif any(k in h for k in ("holiday", "christmas", "new-year")):
            fam = HOLIDAY
        if fam:
            links = [c for c in fam if c != h and rows.get(c, 0) > 0][:8]
        if len(links) < 4:
            for cand in CORE:
                if cand != h and rows.get(cand, 0) > 0 and len(links) < 8:
                    links.append(cand)
    cov[len(links)] += 1
    if len(links) < 4:
        few.append((h, n, len(links)))

print("\nlinks per collection:", dict(sorted(cov.items())))
print("collections with <4 links:", len(few), "of", len(rows))
print("collections with 0 links:", cov.get(0, 0))
for h, n, k in few[:12]:
    print("   %-46s n=%-5d links=%d" % (h, n, k))
