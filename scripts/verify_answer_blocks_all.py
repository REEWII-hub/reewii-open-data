# -*- coding: utf-8 -*-
"""Bring sectional-sofas to 40+ words, then verify all 11 live collection pages."""
import io, json, re, time, urllib.parse, urllib.request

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
    p = json.dumps({"query": q, "variables": v or {}}).encode()
    r = json.loads(urllib.request.urlopen(urllib.request.Request(
        "https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=p,
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=60).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:400])
    return r["data"]


TEXT = ("An L-shaped sectional runs about 120 in along the long side and 90 in where the return comes "
        "out, so plan a room at least 132 in across, plus 36 in of walkway in front of the seats and 6 in "
        "clear at the open end.")
print("new words:", len(TEXT.split()))
ids = {n["handle"]: n["id"] for n in gql('{ collections(first: 3, query: "handle:sectional-sofas") { nodes { id handle } } }')["collections"]["nodes"]}
r = gql("""mutation($m: [MetafieldsSetInput!]!) { metafieldsSet(metafields: $m) { userErrors { message } } }""",
        {"m": [{"ownerId": ids["sectional-sofas"], "namespace": "custom", "key": "answer_block",
                "type": "multi_line_text_field", "value": TEXT}]})
print("userErrors:", r["metafieldsSet"]["userErrors"])

time.sleep(65)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Cache-Control": "no-cache"}
handles = ("sofas", "sofas-by-size", "sectional-sofas", "beds", "storage", "dining-room", "decor",
           "tables", "chairs", "bath", "bedroom")
ok = 0
for hdl in handles:
    u = "https://reewii.com/collections/%s?cb=%d" % (hdl, int(time.time()))
    h = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read().decode("utf-8", "replace")
    m = re.search(r'<p class="rw-aba__a">(.*?)</p>', h, re.S)
    n = re.search(r'<p class="rw-aba__n">(.*?)</p>', h, re.S)
    if m:
        ok += 1
        print("%-16s OK  %2d words | note %s" % (hdl, len(m.group(1).split()), "yes" if n else "NO"))
    else:
        print("%-16s missing" % hdl)
print("\n%d/%d live" % (ok, len(handles)))
