# -*- coding: utf-8 -*-
"""摘掉商品类目菜单（主菜单及其锁定副本）Furniture 子项里的 "Open Data" 链接。

用法：python scripts/menu_remove_open_data.py [--menu HANDLE] [--apply]
默认 dry-run。目标 item 自动识别：标题含 Open Data 且 url 指向 /pages/open-data。
menuUpdate 需要整棵 items 树重放，所以先完整读出现状、逐层重建，
删除目标 item 后原样回写其余字段（title/type/url/resourceId/tags/items）。
"""
import io, json, sys, urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
DIST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist"
TARGET_TITLE = "Open Data"
MENU_HANDLE = "main-menu"
if "--menu" in sys.argv:
    MENU_HANDLE = sys.argv[sys.argv.index("--menu") + 1]


def env():
    d = {}
    for line in io.open(ENV, encoding="utf-8-sig"):
        line = line.strip()
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip().strip('"').strip("'")
    return d


E = env()
SHOP, VER = E["SHOPIFY_SHOP"], E.get("SHOPIFY_API_VERSION", "2026-10")
body = {"client_id": E["SHOPIFY_CLIENT_ID"], "client_secret": E["SHOPIFY_CLIENT_SECRET"],
        "grant_type": "client_credentials"}
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=json.dumps(body).encode(),
    headers={"Content-Type": "application/json"}), timeout=40).read())["access_token"]


def gql(q, v=None):
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER),
                                 data=json.dumps({"query": q, "variables": v or {}}).encode(),
                                 headers={"Content-Type": "application/json", "X-Shopify-Access-Token": TOK})
    out = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in out:
        raise SystemExit("GraphQL error: " + json.dumps(out["errors"], ensure_ascii=False)[:500])
    return out["data"]


Q = """
fragment L3 on MenuItem { id title type url resourceId tags }
fragment L2 on MenuItem { id title type url resourceId tags items { ...L3 } }
fragment L1 on MenuItem { id title type url resourceId tags items { ...L2 } }
query { menus(first: 30) { nodes { id handle title items { ...L1 } } } }
"""


def get_menu(handle):
    for n in gql(Q)["menus"]["nodes"]:
        if n["handle"] == handle:
            return n
    raise SystemExit("menu %s not found" % handle)


m = get_menu(MENU_HANDLE)
BAK = io.open(DIST + r"\menu_%s_backup.json" % MENU_HANDLE.replace("-", "_"),
              "w", encoding="utf-8")
json.dump(m, BAK, ensure_ascii=False, indent=1)
BAK.close()
print("menu", m["handle"], "title=", m["title"], "top items=", len(m["items"]))

# 自动识别目标：标题 = Open Data 且 url 指向 /pages/open-data
targets = set()


def mark(items):
    for it in items:
        if (it["title"] or "").strip().lower() == TARGET_TITLE.lower() \
                and "open-data" in (it["url"] or ""):
            targets.add(it["id"])
        if it.get("items"):
            mark(it["items"])


mark(m["items"])
print("targets:", targets)
if not targets:
    print("该菜单里没有 Open Data 商品项，无需处理。")
    raise SystemExit(0)


def rebuild(items, path=""):
    out = []
    for it in items:
        if it["id"] in targets:
            print("  DROP %s%s" % (path, it["title"]))
            continue
        node = {
            "id": it["id"],
            "title": it["title"],
            "type": it["type"],
            "url": it["url"] or "",
            "resourceId": it["resourceId"],
            "tags": it.get("tags") or [],
        }
        if it.get("items"):
            node["items"] = rebuild(it["items"], path + it["title"] + " > ")
        out.append(node)
    return out


items = rebuild(m["items"])
print("after: top items=", len(items))
for it in items:
    print("  -", it["title"], "sub=", len(it.get("items", [])))

MUT = """
mutation($id:ID!, $title:String!, $handle:String!, $items:[MenuItemUpdateInput!]!) {
  menuUpdate(id:$id, title:$title, handle:$handle, items:$items) {
    menu { id handle title items { id title } }
    userErrors { field message code }
  }
}
"""
if "--apply" not in sys.argv:
    print("\nDRY-RUN. 加 --apply 才真写。")
    raise SystemExit(0)

r = gql(MUT, {"id": m["id"], "title": m["title"], "handle": m["handle"], "items": items})["menuUpdate"]
print("userErrors:", json.dumps(r["userErrors"], ensure_ascii=False))
if r["menu"]:
    print("menu item count after write:", len(r["menu"]["items"]))

# 回读确认
m2 = get_menu(MENU_HANDLE)

def find(items, t):
    for it in items:
        if t.lower() in (it["title"] or "").lower():
            return it
        r = find(it.get("items") or [], t)
        if r:
            return r
    return None

print("回读 main-menu 里还有 Open Data 吗:", bool(find(m2["items"], "open data")))
furn = find(m2["items"], "furniture")
if furn:
    print("Furniture 子项:", [x["title"] for x in furn.get("items", [])])
