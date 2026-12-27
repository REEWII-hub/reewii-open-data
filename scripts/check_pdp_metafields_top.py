# -*- coding: utf-8 -*-
"""检查 AI 落地 Top PDP 的 pdp.* 元字段覆盖与 dims 文本格式（决定能否拆成宽/深/高）。"""
import io, json, re, urllib.parse, urllib.request, csv

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, v=None):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q, "variables": v or {}}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-ga4-ai-landing-pages-2026-12-20.csv"
rows = [r for r in csv.DictReader(io.open(SRC, encoding="utf-8-sig")) if r["type"] in ("product", "pdp_in_collection")][:20]
handles = []
for r in rows:
    p = r["landing_page"]
    m = re.search(r"/products/([^/?#]+)", p)
    if m and m.group(1) not in handles:
        handles.append(m.group(1))
print("handles:", len(handles))

Q = '{ products(first: 1, query: "handle:%s") { nodes { id title metafields(namespace: "pdp", first: 20) { nodes { key value } } } } }'
miss = {"dims": 0, "material": 0, "weight": 0, "care": 0}
samples = []
for h in handles:
    nodes = gql(Q % h)["products"]["nodes"]
    if not nodes:
        print("%-52s NOT FOUND" % h[:52])
        continue
    d = nodes[0]
    mf = {n["key"]: n["value"] for n in d["metafields"]["nodes"]}
    for k in miss:
        if not mf.get(k):
            miss[k] += 1
    if mf.get("dims"):
        samples.append(mf["dims"][:60])
    print("%-52s dims=%-3s mat=%-3s w=%-3s care=%-3s | %s" % (
        h[:52], "Y" if mf.get("dims") else "-", "Y" if mf.get("material") else "-",
        "Y" if mf.get("weight") else "-", "Y" if mf.get("care") else "-",
        (mf.get("dims") or "")[:46]))
print("\nmissing among %d: %s" % (len(handles), miss))
print("\ndims 格式样本:")
for s in samples[:12]:
    print("   ", s)
