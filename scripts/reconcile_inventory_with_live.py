# -*- coding: utf-8 -*-
"""用线上真值校准盘点表：扫全部集合的 custom.answer_block，重写 has_answer_block / chars。"""
import csv, io, json, sys, urllib.parse, urllib.request
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=120).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


Q = """query($c: String) { collections(first: 250, after: $c) { pageInfo { hasNextPage endCursor }
  nodes { handle metafield(namespace: "custom", key: "answer_block") { value } } } }"""
live, cur, pages = {}, None, 0
while True:
    d = gql(Q, {"c": cur})["collections"]
    pages += 1
    for n in d["nodes"]:
        v = (n.get("metafield") or {}).get("value") or ""
        if v.strip():
            live[n["handle"]] = len(v)
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]
print("pages=%d  live blocks=%d" % (pages, len(live)))

p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\reewii-collection-answerblock-inventory.csv"
rows = list(csv.DictReader(io.open(p, encoding="utf-8-sig")))
fields = list(rows[0].keys())
diff = 0
for r in rows:
    h = r["handle"]
    want, wc = ("yes", str(live[h])) if h in live else ("no", "0")
    if r["has_answer_block"] != want or r["answer_block_chars"] != wc:
        diff += 1
    r["has_answer_block"], r["answer_block_chars"] = want, wc
w = csv.DictWriter(io.open(p, "w", encoding="utf-8-sig", newline=""), fieldnames=fields)
w.writeheader()
w.writerows(rows)
yes = sum(1 for r in rows if r["has_answer_block"] == "yes")
print("rows fixed=%d  inventory yes=%d / %d   live blocks not in inventory=%s"
      % (diff, yes, len(rows), [h for h in live if h not in {r["handle"] for r in rows}]))
