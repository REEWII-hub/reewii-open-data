# -*- coding: utf-8 -*-
"""Find collection pairs that serve the same product set under different URLs.

Groups collections by identical product count (>=20), then compares member sets
for the biggest groups only, so the API cost stays bounded.

  python dup_collections.py
out: dist/dup-collections.json
"""
import http.client, io, json, os, ssl, time, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")

rows = json.load(io.open(os.path.join(DIST, "collection-content.json"), encoding="utf-8"))
by_count = collections.defaultdict(list)
for r in rows:
    if r["count"] >= 20:
        by_count[r["count"]].append(r)

groups = {c: v for c, v in by_count.items() if len(v) > 1}
total_members = sum(len(v) for v in groups.values())
print("count-groups with >1 collection: %d, covering %d collections" % (len(groups), total_members))
for c in sorted(groups, key=lambda x: -x)[:15]:
    print("  %5d 件 ×%d: %s" % (c, len(groups[c]), ", ".join(x["handle"] for x in groups[c])))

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


Q = """query($h:String!, $c:String){
  collectionByHandle(handle:$h){
    id handle title products(first:250, after:$c){ pageInfo{hasNextPage endCursor}
      nodes{ id } }
  }
}"""


def member_ids(handle, limit=500):
    ids, cur = [], None
    while len(ids) < limit:
        d = gql(Q, {"h": handle, "c": cur})
        col = d["data"]["collectionByHandle"]
        if not col:
            return None
        conn = col["products"]
        ids += [n["id"] for n in conn["nodes"]]
        if not conn["pageInfo"]["hasNextPage"]:
            break
        cur = conn["pageInfo"]["endCursor"]
        time.sleep(0.1)
        # last page == 250 means there may be more, but count>=250 truncates anyway
        if len(ids) >= col and False:
            break
    return set(ids)


findings = []
# only look at groups where members are <= 250 items so the whole set is readable
small = {c: v for c, v in groups.items() if c <= 250}
print("\nchecking %d groups with <=250 items" % len(small))
cache = {}
for cnt, members in sorted(small.items(), reverse=True):
    sets = []
    for m in members:
        if m["handle"] not in cache:
            cache[m["handle"]] = member_ids(m["handle"], limit=cnt)
        s = cache[m["handle"]]
        if s and len(s) >= cnt:
            sets.append((m["handle"], s))
    if len(sets) < 2:
        continue
    base_h, base_s = sets[0]
    for h2, s2 in sets[1:]:
        j = len(base_s & s2) / float(max(1, min(len(base_s), len(s2))))
        if j >= 0.9:
            findings.append({"count": cnt, "a": base_h, "b": h2, "overlap": round(j, 3)})
            print("  DUP %-30s == %-30s overlap %.2f (%d items)" % (base_h, h2, j, cnt))

json.dump(findings, io.open(os.path.join(DIST, "dup-collections.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nduplicate pairs:", len(findings))
