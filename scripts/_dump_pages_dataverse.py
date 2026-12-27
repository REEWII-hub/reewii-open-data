# -*- coding: utf-8 -*-
"""导出三个待改页面的 body，并打印 Dataverse 上下文。"""
import io, json, os, re, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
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


def gql(q):
    p = json.dumps({"query": q}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


OUT = os.path.join(ROOT, "dist", "page_dump")
os.makedirs(OUT, exist_ok=True)
for h in ["open-data", "cite-reewii-open-data", "open-data-changelog"]:
    d = gql('{ pages(first: 1, query: "handle:%s") { nodes { id handle title body } } }' % h)["pages"]["nodes"]
    if not d:
        print("MISSING", h)
        continue
    p = d[0]
    io.open(os.path.join(OUT, h + ".html"), "w", encoding="utf-8").write(p["body"])
    print("\n=== %s | id %s | %d chars" % (h, p["id"], len(p["body"])))
    for m in re.finditer(r"Dataverse|10\.7910", p["body"]):
        s = max(0, m.start() - 320)
        print("   ...", re.sub(r"\s+", " ", p["body"][s:m.start() + 400])[-700:])
