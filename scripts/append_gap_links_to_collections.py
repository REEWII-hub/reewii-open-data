# -*- coding: utf-8 -*-
"""Append one contextual internal link paragraph to 10 collection descriptions (gap-page link equity)."""
import io, json, urllib.parse, urllib.request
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
        headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}), timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:600])
    return r["data"]


ADD = {
 "sectionals": '<p>Not sure how much floor a sectional needs? The <a href="/pages/apartment-furniture-clearance-chart">apartment furniture clearance chart</a> gives the room depth for a studio, a one-bed and a two-bed.</p>',
 "dining-tables": '<p>For the room around the table, the <a href="/pages/apartment-furniture-clearance-chart">apartment clearance chart</a> shows which table size still leaves a walkway in a studio or one-bed.</p>',
 "bed-frames": '<p>The <a href="/pages/apartment-furniture-clearance-chart">apartment clearance chart</a> gives the bedroom footprint each bed size needs, from studio to two-bed.</p>',
 "kitchen-islands-carts": '<p>Planning an island? The <a href="/pages/apartment-furniture-clearance-chart">apartment clearance chart</a> pairs each kitchen layout with the aisle it needs.</p>',
 "apartment-sofas": '<p>The <a href="/pages/apartment-furniture-clearance-chart">apartment furniture clearance chart</a> lists the sofa, coffee table and walkway that fit a studio, a one-bed and a two-bed.</p>',
 "home-office-desks": '<p>The <a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline page</a> explains why 36 in clears a route but 42 in is what a chair needs behind a desk.</p>',
 "bar-stools": '<p>The <a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline page</a> shows where knee and toe clearance numbers stop matching the published standard.</p>',
 "tv-stands-and-media": '<p>The <a href="/pages/apartment-furniture-clearance-chart">apartment clearance chart</a> gives the viewing distance and walkway each screen size leaves behind.</p>',
 "dining-chairs": '<p>The <a href="/pages/apartment-furniture-clearance-chart">apartment clearance chart</a> shows how much room behind the chair a small dining area can spare.</p>',
 "rugs": '<p>For the exact dimensions, see <a href="/pages/rug-size-for-living-room">what size rug for a living room</a>.</p>',
}

q = '{ collections(first: 20, query: %s) { nodes { id handle descriptionHtml } } }' % json.dumps(
    " OR ".join("handle:%s" % h for h in ADD))
nodes = {n["handle"]: n for n in gql(q)["collections"]["nodes"]}

MUT = """mutation($input: CollectionUpdateInput!) {
  collectionUpdate(collection: $input) {
    collection { handle }
    userErrors { field message } } }"""

for h, para in ADD.items():
    n = nodes.get(h)
    if not n:
        print("MISSING", h)
        continue
    cur = n["descriptionHtml"] or ""
    if "/pages/apartment-furniture-clearance-chart" in cur or "/pages/ada-vs-design-guideline-clearance" in cur \
       or "/pages/rug-size-for-living-room" in cur:
        print("SKIP (already linked)", h)
        continue
    new = cur.rstrip() + "\n" + para
    r = gql(MUT, {"input": {"id": n["id"], "descriptionHtml": new}})["collectionUpdate"]
    print("%-22s %d -> %d chars  userErrors=%s" % (h, len(cur), len(new), r["userErrors"]))
