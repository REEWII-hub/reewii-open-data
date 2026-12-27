# -*- coding: utf-8 -*-
"""Analyze product titles: quote residue + duplicate groups with option data."""
import http.client, io, json, os, re, ssl, collections

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
ENV = os.path.join(ROOT, "reewii-seo", ".env")
OUT = os.path.join(ROOT, "reewii-open-data", "dist", "title-audit.json")

env = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "")
HOST = SHOP + ".myshopify.com"
PATH = "/admin/api/%s/graphql.json" % env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
c = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=60)
c.set_tunnel(HOST, 443)
body = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
        % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
c.request("POST", "/admin/oauth/access_token", body=body,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(c.getresponse().read().decode())["access_token"]
print("token ok", flush=True)
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def gql(q, v):
    c.request("POST", PATH, body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
    return json.loads(c.getresponse().read().decode())


Q = """query($c:String){ products(first:100, after:$c, sortKey:ID){ pageInfo{hasNextPage endCursor}
 edges{ node{ id handle title status productType
   options{ name values }
   variants(first:1){ edges{ node{ title } } } } } } }"""

seen = 0; cur = None
rows = []
while True:
    d = gql(Q, {"c": cur})
    blk = d["data"]["products"]
    for ed in blk["edges"]:
        n = ed["node"]; seen += 1
        rows.append({"id": n["id"], "handle": n["handle"], "title": n["title"] or "",
                     "status": n["status"], "type": n["productType"] or "",
                     "opts": [[o["name"], o["values"]] for o in (n["options"] or [])]})
    if seen % 5000 < 100:
        print("%s scanned %d" % (__import__("time").strftime("%H:%M:%S"), seen), flush=True)
    if not blk["pageInfo"]["hasNextPage"]:
        break
    cur = blk["pageInfo"]["endCursor"]

json.dump(rows, io.open(os.path.join(ROOT, "reewii-open-data", "dist", "products-titles.json"), "w", encoding="utf-8"), ensure_ascii=False)

LEAD = re.compile(u'^[\\s\\u0022\\u0027\\u201c\\u201d\\u2018\\u2019\\u300c\\u300d]+')
quirky = [r for r in rows if LEAD.search(r["title"])]
print("leading quote residue:", len(quirky), flush=True)
print("samples:", [r["title"][:40] for r in quirky[:5]], flush=True)

norm = lambda s: re.sub(r"\\s+", " ", s.strip().lower())
groups = collections.defaultdict(list)
for r in rows:
    groups[norm(r["title"])].append(r)
dups = {k: v for k, v in groups.items() if len(v) > 1}
print("duplicate groups:", len(dups), "products:", sum(len(v) for v in dups.values()), flush=True)

# how many groups can be differentiated by a shared option whose values differ
def diffable(members):
    names = set()
    for m in members:
        for nm, _ in m["opts"]:
            names.add(nm)
    best = None
    for nm in names:
        vals = []
        ok = True
        for m in members:
            got = None
            for n2, vs in m["opts"]:
                if n2 == nm:
                    got = vs
            if not got or len(got) != 1:
                ok = False
                break
            vals.append(got[0])
        if ok and len(set(vals)) == len(members):
            best = (nm, vals)
            break
    return best

stat = {"groups_diffable": 0, "groups_not": 0, "products_diffable": 0,
        "by_option": collections.Counter(), "len_buckets": collections.Counter()}
details = []
for k, v in dups.items():
    d0 = diffable(v)
    lens = [len(m["title"]) for m in v]
    if d0:
        stat["groups_diffable"] += 1
        stat["products_diffable"] += len(v)
        stat["by_option"][d0[0]] += 1
        details.append({"title": v[0]["title"], "n": len(v), "option": d0[0], "values": d0[1],
                        "maxlen": max(lens)})
    else:
        stat["groups_not"] += 1
for m in rows:
    L = len(m["title"])
    stat["len_buckets"][("<=40" if L <= 40 else "41-60" if L <= 60 else "61-80" if L <= 80 else ">80")] += 1

res = {"scanned": seen, "quote_residue": len(quirky),
       "dup_groups": len(dups), "dup_products": sum(len(v) for v in dups.values()),
       "diffable_groups": stat["groups_diffable"], "diffable_products": stat["products_diffable"],
       "not_diffable_groups": stat["groups_not"],
       "by_option": stat["by_option"].most_common(10),
       "len_buckets": dict(stat["len_buckets"]),
       "quote_samples": [r["title"] for r in quirky[:15]],
       "diffable_samples": sorted(details, key=lambda x: -x["n"])[:10]}
json.dump(res, io.open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("quote_samples", "diffable_samples")}, ensure_ascii=False, indent=1), flush=True)
for s in res["diffable_samples"][:5]:
    print("  dup:", s["title"][:55], "| x", s["n"], "|", s["option"], s["values"][:4], flush=True)
