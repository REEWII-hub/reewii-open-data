# -*- coding: utf-8 -*-
"""补齐 Top AI 落地页里缺 pdp.dims / pdp.material 的 PDP：先从商品描述里找可核对的事实，不猜。"""
import io, json, re, sys, urllib.parse, urllib.request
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


def gql(q):
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=json.dumps({"query": q}).encode(),
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:300])
    return r["data"]


HANDLES = [
    "spotlight-indoor-rechargeable-battery-picture-lights-wireless-uplights-with-remote-dimmable-3-color-temperatures-timer",
    "100-cotton-filled-comforter-all-seasons-cotton-comforter-queen-size-grey",
]
for h in HANDLES:
    n = gql('{ products(first:1, query:"handle:%s"){ nodes{ handle title descriptionHtml metafields(namespace:"pdp",first:20){ nodes{ key value } } } } }' % h)["products"]["nodes"][0]
    txt = re.sub(r"<[^>]+>", " ", n["descriptionHtml"] or "")
    txt = re.sub(r"\s+", " ", txt)
    print("=" * 90)
    print(n["title"][:90])
    print("  metas:", {m["key"]: m["value"][:40] for m in n["metafields"]["nodes"]})
    hits = [s for s in re.split(r"(?<=[.;])\s", txt) if re.search(r"\d+(\.\d+)?\s*(in|inch|\"|”|cm)", s, re.I)]
    print("  尺寸候选句 %d 条:" % len(hits))
    for s in hits[:8]:
        print("   -", s[:230])
