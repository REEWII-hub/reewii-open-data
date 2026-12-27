# -*- coding: utf-8 -*-
"""Enumerate every style sub-collection, find products claimed by 2+ styles in the
same room, and score each product against style keyword lexicons to pick one owner.
Dry-run by default; --apply removes the losers with collectionRemoveProducts."""
import http.client, io, json, ssl, re, sys, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
APPLY = "--apply" in sys.argv
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    C.request("POST", "/admin/api/%s/graphql.json" % API,
              body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    d = json.loads(C.getresponse().read().decode())
    if "errors" in d:
        print("GQLERR", json.dumps(d["errors"])[:240])
    return d.get("data") or {}


STYLE_PREFIX = ["boho", "rustic", "traditional", "japandi", "industrial", "contemporary",
                "farmhouse", "minimalist", "scandinavian", "mid-century", "mid-century-modern",
                "modern", "glam", "french-country", "shabby-chic"]
LEX = {
    "boho": ["rattan", "cane", "wicker", "macrame", "seagrass", "tassel", "boho", "bohemian", "jute"],
    "japandi": ["japandi", "light oak", "oak", "weathered", "minimalist", "japanese", "zen", "natural wood"],
    "rustic": ["rustic", "barnwood", "reclaimed", "distressed", "farm", "weathered wood", "log"],
    "farmhouse": ["farmhouse", "plaid", "checkered", "shiplap", "cottage", "country"],
    "industrial": ["industrial", "pipe", "metal", "iron", "steel", "loft", "rivet"],
    "mid-century": ["mid-century", "mid century", "walnut", "tapered", "retro", "eames"],
    "glam": ["glam", "mirrored", "gold", "velvet", "diamond", "crystal", "chrome"],
    "scandinavian": ["scandi", "nordic", "white oak", "light wood", "hygge"],
    "traditional": ["traditional", "cherry", "espresso", "classic", "carved", "mahogany"],
    "contemporary": ["contemporary", "sleek", "modern", "architectural", "high gloss"],
    "minimalist": ["minimalist", "minimal", "simple", "clean line"],
    "modern": ["modern", "contemporary", "sleek"],
    "french-country": ["french", "provence", "louis", "toile", "carved"],
    "shabby-chic": ["shabby", "chic", "distressed white", "antique white"],
}

# full collection list
allc, cur = [], None
Q = """query($c:String){ collections(first:250, after:$c){ pageInfo{hasNextPage endCursor}
  nodes{ id handle title productsCount{count} } } }"""
while True:
    d = gql(Q, {"c": cur})
    cs = d["collections"]
    allc += cs["nodes"]
    if not cs["pageInfo"]["hasNextPage"]:
        break
    cur = cs["pageInfo"]["endCursor"]
style_colls = [c for c in allc if any(c["handle"] == p or c["handle"].startswith(p + "-")
                                      for p in STYLE_PREFIX)]
print("total collections:", len(allc), " style collections:", len(style_colls))


def style_of(handle):
    for p in sorted(STYLE_PREFIX, key=len, reverse=True):
        if handle == p or handle.startswith(p + "-"):
            return "mid-century" if p in ("mid-century", "mid-century-modern") else p
    return None


def room_of(handle, style):
    rest = handle[len(style):].lstrip("-")
    return rest or "_root"


PQ = """query($id:ID!,$c:String){ node(id:$id){ ... on Collection {
  products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
    nodes{ id title productType tags } } } } }"""
claims = collections.defaultdict(dict)   # product -> {style|room: collinfo}
prod_meta = {}
for c in style_colls:
    st, room = style_of(c["handle"]), room_of(c["handle"], style_of(c["handle"]))
    if not st:
        continue
    cur2, n = None, 0
    while True:
        d = gql(PQ, {"id": c["id"], "c": cur2})
        node = (d.get("node") or {})
        ps = (node.get("products") or {})
        for p in ps.get("nodes") or []:
            prod_meta[p["id"]] = p
            claims[p["id"]][(st, room)] = c["id"]
            n += 1
        if not (ps.get("pageInfo") or {}).get("hasNextPage"):
            break
        cur2 = ps["pageInfo"]["endCursor"]
    print("  %-34s style=%-14s room=%-22s n=%d" % (c["handle"], st, room, n))

print("\nproducts in style collections:", len(claims))

# conflicts: same room, 2+ styles
conf = []
for pid, m in claims.items():
    by_room = collections.defaultdict(list)
    for (st, room) in m:
        by_room[room].append(st)
    for room, sts in by_room.items():
        if len(set(sts)) > 1:
            conf.append((pid, room, sorted(set(sts))))
print("conflicting (product, room) pairs with 2+ styles:", len(conf))


def score(p, style):
    txt = " ".join([p["title"] or "", p["productType"] or "", " ".join(p["tags"] or [])]).lower()
    return sum(1 for kw in LEX.get(style, []) if kw in txt)


plan, ambiguous, no_evidence = [], [], 0
for pid, room, sts in conf:
    p = prod_meta[pid]
    sc = {s: score(p, s) for s in sts}
    best = max(sc.values())
    winners = [s for s, v in sc.items() if v == best]
    if best == 0:
        no_evidence += 1
        continue
    if len(winners) > 1:
        ambiguous.append((pid, room, sc))
        continue
    win = winners[0]
    losers = [s for s in sts if s != win]
    plan.append((pid, room, win, losers, sc, p["title"][:60]))

print("plan (auto-dedup):", len(plan), " ambiguous:", len(ambiguous), " no-evidence:", no_evidence)

# remove losers
removals = collections.defaultdict(list)   # collection id -> product ids
for pid, room, win, losers, sc, title in plan:
    for s in losers:
        cid = claims[pid][(s, room)]
        removals[cid].append(pid)

print("collections affected:", len(removals), " total removals:", sum(len(v) for v in removals.values()))
for cid, pids in sorted(removals.items(), key=lambda kv: -len(kv[1]))[:12]:
    h = next(c["handle"] for c in style_colls if c["id"] == cid)
    print("  %-36s %d" % (h, len(pids)))

io.open(ROOT + r"\reewii-open-data\dist\style-dedup-plan.json", "w", encoding="utf-8").write(
    json.dumps({"plan": [{"product": pid, "title": t, "room": r, "win": w, "lose": l, "scores": s}
                         for pid, r, w, l, s, t in plan],
                "ambiguous": [{"product": pid, "room": r, "scores": s} for pid, r, s in ambiguous],
                "removals": {cid: pids for cid, pids in removals.items()}},
               ensure_ascii=False, indent=1))
print("saved dist\\style-dedup-plan.json")

if APPLY:
    M = """mutation($id:ID!,$p:[ID!]!){ collectionRemoveProducts(id:$id, productIds:$p){
      userErrors{ field message } } }"""
    ok = 0
    for cid, pids in removals.items():
        for i in range(0, len(pids), 50):
            d = gql(M, {"id": cid, "p": pids[i:i + 50]})
            err = ((d.get("collectionRemoveProducts") or {}).get("userErrors")) or []
            if err:
                print("  ERR", cid, json.dumps(err)[:200])
            else:
                ok += len(pids[i:i + 50])
    print("removed:", ok)
