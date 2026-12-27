# -*- coding: utf-8 -*-
"""Cheap duplicate detection: compare collection ruleSets + types; sample the fall series."""
import http.client, io, json, os, ssl, time

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
DIST = os.path.join(ROOT, "reewii-open-data", "dist")
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE


def conn():
    C = http.client.HTTPSConnection("127.0.0.1", 7890, context=CTX, timeout=180)
    C.set_tunnel(SHOP, 443)
    b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
         % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
    C.request("POST", "/admin/oauth/access_token", body=b,
              headers={"Content-Type": "application/x-www-form-urlencoded"})
    tok = json.loads(C.getresponse().read().decode())["access_token"]
    return C, {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


C, H = conn()


def gql(q, v, tries=3):
    for i in range(tries):
        try:
            C.request("POST", "/admin/api/%s/graphql.json" % API,
                      body=json.dumps({"query": q, "variables": v}).encode(), headers=H)
            d = json.loads(C.getresponse().read().decode())
            if "errors" in d:
                print("ERR", json.dumps(d["errors"], ensure_ascii=False)[:200])
            return d.get("data") or {}
        except Exception as e:
            print("retry", type(e).__name__); time.sleep(2)
    return {}


Q = """query($c:String){ collections(first:250, after:$c, sortKey:TITLE){ pageInfo{hasNextPage endCursor}
  nodes{ handle title productsCount{count}
         ruleSet{ appliedDisjunctively rules{ column relation condition } } } } }"""

rows, cur = [], None
while True:
    d = gql(Q, {"c": cur})
    c = d.get("collections") or {}
    rows += c.get("nodes", [])
    if not c or not c["pageInfo"]["hasNextPage"]:
        break
    cur = c["pageInfo"]["endCursor"]
print("collections:", len(rows))


def sig(r):
    rs = r.get("ruleSet") or {}
    rules = rs.get("rules") or []
    if not rules:
        return "MANUAL"
    return "SMART:" + str(sorted("%s|%s|%s" % (x["column"], x["relation"], x["condition"])
                                 for x in rules))


STYLE = ["boho", "glam", "rustic", "modern", "japandi", "traditional", "industrial",
         "minimalist", "farmhouse", "contemporary", "scandinavian", "french-country",
         "shabby-chic", "mid-century"]


def style_of(h):
    for s in STYLE:
        if h == s or h.startswith(s + "-"):
            return s
    return None


groups = {}
for r in rows:
    s = style_of(r["handle"])
    if not s:
        continue
    groups.setdefault(sig(r), []).append(r)

print("\n=== identical rule signatures inside a style ===")
dupe_plan = []
for s, members in sorted(groups.items()):
    if len(members) < 2:
        continue
    styles = {style_of(m["handle"]) for m in members}
    counts = {m["productsCount"]["count"] for m in members}
    print("\n[%s] %d collections, counts=%s" % (s[:90], len(members), sorted(counts)[:6]))
    for m in sorted(members, key=lambda x: x["handle"]):
        print("   %-52s %5d  %s" % (m["handle"], m["productsCount"]["count"], m["title"][:40]))
    if len(counts) == 1 and s != "MANUAL":
        dupe_plan.append({"signature": s, "count": list(counts)[0],
                          "members": [m["handle"] for m in sorted(members, key=lambda x: x["handle"])]})

print("\n=== MANUAL clusters with identical counts, per style ===")
per = {}
for r in rows:
    s = style_of(r["handle"])
    if s and sig(r) == "MANUAL":
        per.setdefault((s, r["productsCount"]["count"]), []).append(r["handle"])
for (s, n), hs in sorted(per.items()):
    if len(hs) > 1:
        print("%-16s %4d  %s" % (s, n, ", ".join(sorted(hs))))

json.dump({"dupe_plan": dupe_plan,
           "rows": [{"h": r["handle"], "n": r["productsCount"]["count"], "sig": sig(r)[:120]}
                    for r in rows]},
          io.open(os.path.join(DIST, "style-rule-audit.json"), "w", encoding="utf-8"),
          ensure_ascii=False)
print("\nsaved dist/style-rule-audit.json")
