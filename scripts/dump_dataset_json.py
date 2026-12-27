# -*- coding: utf-8 -*-
"""Dump the dataset_json metafield of every data page + save a backup file."""
import io, json, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"]
tok = json.load(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP,
    data=json.dumps({"client_id": cfg["SHOPIFY_CLIENT_ID"],
                     "client_secret": cfg["SHOPIFY_CLIENT_SECRET"],
                     "grant_type": "client_credentials"}).encode(),
    headers={"Content-Type": "application/json"}), timeout=60))["access_token"]
URL = "https://%s/admin/api/%s/graphql.json" % (SHOP, VER)


def gql(q, v=None):
    req = urllib.request.Request(URL, data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json",
                                          "X-Shopify-Access-Token": tok})
    return json.load(urllib.request.urlopen(req, timeout=120))


q = """query($cursor:String){pages(first:50,after:$cursor){
  pageInfo{hasNextPage endCursor}
  nodes{id handle title
    ds:metafield(namespace:"custom",key:"dataset_json"){value type}
  }}}"""
out, cur = [], None
while True:
    r = gql(q, {"cursor": cur})
    d = r["data"]["pages"]
    out.extend(d["nodes"])
    if not d["pageInfo"]["hasNextPage"]:
        break
    cur = d["pageInfo"]["endCursor"]

with_ds = [n for n in out if n["ds"]]
print("pages:", len(out), "| with dataset_json:", len(with_ds))
io.open(DIST + r"\dataset_json_backup_20261220.json", "w", encoding="utf-8").write(
    json.dumps(with_ds, ensure_ascii=False, indent=1))
sample = json.loads(with_ds[0]["ds"]["value"])
print("sample handle:", with_ds[0]["handle"])
print(json.dumps(sample, ensure_ascii=False, indent=1)[:1800])
print("\nkeys:", list(sample.keys()))
for n in with_ds:
    try:
        j = json.loads(n["ds"]["value"])
        print("  %-38s keys=%d version=%s" % (n["handle"], len(j), j.get("version") or j.get("versionName")))
    except Exception as e:
        print("  !! invalid json", n["handle"], e)
