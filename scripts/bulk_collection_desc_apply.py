# -*- coding: utf-8 -*-
"""写入：collectionUpdate 补 descriptionHtml + 收紧 seo.description。用法：python bulk_collection_desc_apply.py [apply|verify]"""
import io, json, os, sys, time, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "apply").lower()
env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
os.environ["HTTPS_PROXY"] = os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]


def gql(q, variables=None):
    p = json.dumps({"query": q, "variables": variables or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


plan = json.load(io.open(os.path.join(ROOT, "dist", "_coll_desc_plan.json"), encoding="utf-8"))
IDS = json.load(io.open(os.path.join(ROOT, "dist", "_coll_ids.json"), encoding="utf-8"))
MUT = '''mutation upd($input: CollectionInput!) { collectionUpdate(input: $input) {
  collection { handle descriptionHtml seo { title description } }
  userErrors { field message } } }'''

if MODE == "apply":
    ok, bad = 0, []
    for i, p in enumerate(plan, 1):
        d = gql(MUT, {"input": {"id": IDS[p["handle"]], "descriptionHtml": p["html"],
                                "seo": {"description": p["meta"]}}})["collectionUpdate"]
        ue = d["userErrors"]
        if ue:
            bad.append((p["handle"], ue))
        else:
            ok += 1
        if i % 20 == 0 or i == len(plan):
            print("progress %d/%d ok=%d bad=%d" % (i, len(plan), ok, len(bad)), flush=True)
    print("APPLIED ok:", ok, "| failed:", len(bad))
    for x in bad[:10]:
        print("  FAIL", x)
    json.dump(bad, io.open(os.path.join(ROOT, "dist", "_coll_desc_failures.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)

else:
    cur, rows = None, []
    while True:
        after = ', after: "%s"' % cur if cur else ""
        c = gql('{ collections(first: 100%s) { pageInfo { hasNextPage endCursor } nodes { handle title '
                'descriptionHtml productsCount { count } seo { description } } } }' % after)["collections"]
        rows += [{"handle": x["handle"], "desc": x["descriptionHtml"] or "",
                  "meta": (x["seo"]["description"] or ""), "count": x["productsCount"]["count"],
                  "title": x["title"]} for x in c["nodes"]]
        if not c["pageInfo"]["hasNextPage"]:
            break
        cur = c["pageInfo"]["endCursor"]
    d = {r["handle"]: r for r in rows}
    short = [r for r in rows if len(r["desc"]) < 400]
    off = [r for r in rows if not (110 <= len(r["meta"]) <= 165)]
    okn = 0
    for p in plan:
        r = d.get(p["handle"])
        if r and len(r["desc"]) >= 500 and r["meta"] == p["meta"] and "/pages/" in r["desc"] \
                and "/collections/" in r["desc"]:
            okn += 1
    print("VERIFY plan=%d pass=%d | collections=%d | desc<400: %d | meta off-range: %d"
          % (len(plan), okn, len(rows), len(short), len(off)))
    for r in short[:10]:
        print("  short:", r["handle"], len(r["desc"]))
    for r in off[:10]:
        print("  meta:", r["handle"], len(r["meta"]))
