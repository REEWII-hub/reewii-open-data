# -*- coding: utf-8 -*-
"""Where does /llms.txt really come from? Compare live /agents.md, and probe theme files."""
import io, json, re, time, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
cfg = {}
for line in io.open(ENV, encoding="utf-8-sig").read().splitlines():
    if "=" in line:
        k, v = line.split("=", 1)
        cfg[k.strip()] = v.strip()
SHOP, VER, THEME = cfg["SHOPIFY_SHOP"], cfg["SHOPIFY_API_VERSION"], cfg["SHOPIFY_THEME_ID"]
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
    return json.load(urllib.request.urlopen(req, timeout=90))


r = gql("""query($id:ID!){theme(id:$id){files(first:250,filenames:[
 "templates/llms.txt.liquid","assets/llms.txt","snippets/llms.txt","templates/agents.md.liquid"]){nodes{filename size}}}}""",
        {"id": THEME})
print("theme files probe:", json.dumps(r.get("data", r), ensure_ascii=False)[:500])

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"
for path in ["/agents.md", "/llms.txt"]:
    req = urllib.request.Request("https://reewii.com" + path + "?v=%d" % int(time.time()),
                                 headers={"User-Agent": UA})
    resp = urllib.request.urlopen(req, timeout=60)
    body = resp.read().decode("utf-8", "ignore")
    print("=" * 60)
    print(path, "| chars", len(body), "| ctype", resp.headers.get("content-type"),
          "| cf-cache", resp.headers.get("cf-cache-status"), "| age", resp.headers.get("age"))
    print("  has 10.5281:", "10.5281" in body, "| has 'Permanent identifiers':", "Permanent identifiers" in body)
    print("  server:", resp.headers.get("server"))
