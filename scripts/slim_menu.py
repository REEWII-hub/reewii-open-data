# -*- coding: utf-8 -*-
"""Slim the mega menu: cap level-2 items (12) and level-3 links (6, + 'All X' link).

Patches only snippets/drawer-menu.liquid (the snippet that renders both the desktop
panels and the mobile drawer). Backs up the current file, uploads, and reports diff.
"""
import io, json, re, urllib.request, urllib.parse

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
env = dict(l.strip().split("=", 1) for l in
           io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env",
                   encoding="utf-8-sig").read().splitlines() if "=" in l and not l.strip().startswith("#"))
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
VER = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=30).read())["access_token"]


def gql(q, v=None):
    payload = json.dumps({"query": q, "variables": v or {}}).encode()
    req = urllib.request.Request("https://%s/admin/api/%s/graphql.json" % (SHOP, VER), data=payload,
                                 headers={"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"})
    r = json.loads(urllib.request.urlopen(req, timeout=90).read())
    if "errors" in r:
        raise RuntimeError(json.dumps(r["errors"])[:500])
    return r


F = "snippets/drawer-menu.liquid"
Q = """query($id:ID!, $f:[String!]){ theme(id:$id){ files(first:3, filenames:$f){ nodes{ filename
  size body{ ... on OnlineStoreThemeFileBodyText{ content } } } } } }"""
cur = gql(Q, {"id": THEME, "f": [F]})["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
io.open(BASE + r"\dist\drawer_menu_before_slim.liquid", "w", encoding="utf-8").write(cur)
print("current size:", len(cur))

OLD2 = "{% for childlink in link.links %}"
NEW2 = "{% for childlink in link.links limit: 12 %}"
OLD3 = "{% for grandchildlink in childlink.links %}"
NEW3 = "{% for grandchildlink in childlink.links limit: 6 %}"

for old in (OLD2, OLD3):
    assert cur.count(old) == 1, (old, cur.count(old))

patched = cur.replace(OLD2, NEW2).replace(OLD3, NEW3)

# add a "All <parent>" link when the level-3 list was truncated
anchor = """                                      {% endfor %}
                                    </ul>"""
assert patched.count(anchor) == 1, patched.count(anchor)
insert = """                                      {% endfor %}
                                      {% if childlink.links.size > 6 %}
                                        <li class="drawer-menu-item mt-1.5 mega-menu__item">
                                          <a class="link-animation relative link p-break-words font-normal" href="{{ childlink.url }}">All {{ childlink.title | escape }} &rarr;</a>
                                        </li>
                                      {% endif %}
                                    </ul>"""
patched = patched.replace(anchor, insert)
io.open(BASE + r"\dist\drawer_menu_after_slim.liquid", "w", encoding="utf-8").write(patched)
print("patched size:", len(patched), "| added", len(patched) - len(cur), "chars")

UP = """mutation($themeId:ID!, $files:[OnlineStoreThemeFilesUpsertFileInput!]!){
  themeFilesUpsert(themeId:$themeId, files:$files){ userErrors{ filename message } } }"""
r = gql(UP, {"themeId": THEME, "files": [{"filename": F, "body": {"type": "TEXT", "value": patched}}]})
print("upload:", r["data"]["themeFilesUpsert"]["userErrors"] or "OK")
chk = gql(Q, {"id": THEME, "f": [F]})["data"]["theme"]["files"]["nodes"][0]["body"]["content"]
print("readback has limit:12 ->", "link.links limit: 12" in chk,
      "| limit:6 ->", "childlink.links limit: 6" in chk, "| size", len(chk))
