# -*- coding: utf-8 -*-
"""Store-wide product title / SEO audit (read-only). Saves findings to dist/."""
import io, json, re, time, urllib.request, urllib.parse
from collections import Counter, defaultdict

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines()
           if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
body = urllib.parse.urlencode({"grant_type": "client_credentials",
                               "client_id": env["SHOPIFY_CLIENT_ID"],
                               "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(
    urllib.request.Request("https://%s/admin/oauth/access_token" % SHOP, data=body), timeout=30).read())["access_token"]


def gql(q, v=None, retries=3):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    for i in range(retries):
        try:
            req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                         headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
            r = json.loads(urllib.request.urlopen(req, timeout=90).read())
            if "errors" in r:
                raise RuntimeError(json.dumps(r["errors"])[:200])
            return r
        except Exception as e:
            if i == retries - 1:
                raise
            time.sleep(2 + 2 * i)


Q = """query($after:String){ products(first:250, after:$after){
 pageInfo{hasNextPage endCursor}
 edges{ node{ id handle title status productType seo{ title description } } } } }"""

rows, after, page = [], None, 0
while True:
    d = gql(Q, {"after": after})["data"]["products"]
    rows += [e["node"] for e in d["edges"]]
    page += 1
    if page % 20 == 0:
        print("  ... %d products" % len(rows), flush=True)
    if not d["pageInfo"]["hasNextPage"]:
        break
    after = d["pageInfo"]["endCursor"]

print("total products:", len(rows))

QUOTE = re.compile(r'^[\s\"\'“”‘’`«»]+|[\s\"\'“”‘’`«»]+$')
MULTI = re.compile(r"\s{2,}")
issues = defaultdict(list)
titles = Counter()

for p in rows:
    t = p["title"] or ""
    titles[t.strip().lower()] += 1
    if QUOTE.search(t) and QUOTE.sub("", t) != "":
        issues["quote"].append(p)
    if MULTI.search(t):
        issues["space"].append(p)
    if re.search(r"[,;:\-–—\|/·]+$", t.strip()):
        issues["trail_punct"].append(p)
    if "<Old SKU" in t:
        issues["old_sku"].append(p)
    if len(t) > 130:
        issues["long_title"].append(p)
    seo_t = (p["seo"] or {}).get("title") or ""
    seo_d = (p["seo"] or {}).get("description") or ""
    if len(seo_t) > 70:
        issues["seo_title_70"].append(p)
    if not seo_d.strip():
        issues["no_meta_desc"].append(p)
    elif not (70 <= len(seo_d) <= 170):
        issues["meta_desc_len"].append(p)

dups = {t: c for t, c in titles.items() if c > 1}
print("\n--- findings ---")
for k in ["quote", "space", "trail_punct", "old_sku", "long_title", "seo_title_70", "no_meta_desc", "meta_desc_len"]:
    print("%-16s %d" % (k, len(issues[k])))
print("duplicate title groups: %d (covering %d products)" % (len(dups), sum(dups.values())))

for k in ["quote", "space", "trail_punct"]:
    print("\n  sample [%s]" % k)
    for p in issues[k][:6]:
        print("    %-40s %r" % (p["handle"][:40], p["title"][:70]))

print("\n  sample [no_meta_desc]")
for p in issues["no_meta_desc"][:5]:
    print("    %-40s %s" % (p["handle"][:40], p["title"][:60]))

io.open(BASE + r"\dist\product_title_audit.json", "w", encoding="utf-8").write(json.dumps({
    "total": len(rows),
    "issues": {k: [{"id": p["id"], "handle": p["handle"], "title": p["title"],
                    "seo_title": (p["seo"] or {}).get("title"),
                    "seo_desc": (p["seo"] or {}).get("description")} for p in v]
               for k, v in issues.items()},
    "dup_groups": sorted(dups.items(), key=lambda x: -x[1])[:200],
}, ensure_ascii=False, indent=1))
print("\nsaved dist/product_title_audit.json")
