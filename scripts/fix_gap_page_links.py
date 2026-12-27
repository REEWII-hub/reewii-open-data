# -*- coding: utf-8 -*-
"""1) 校验新页里的内链是否都有对应页面  2) 修正 furniture-clearances -> furniture-clearance-dimensions
   3) 在 furniture-clearance-dimensions / bedroom-circulation 里挂回链"""
import io, json, os, urllib.error, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"]
proxy = "http://127.0.0.1:7890"
opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


def req(method, url, payload=None, headers=None, form=False):
    data, hd = None, dict(headers or {})
    if payload is not None:
        if form:
            data = urllib.parse.urlencode(payload).encode()
            hd["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = json.dumps(payload).encode()
            hd["Content-Type"] = "application/json"
    r = urllib.request.Request(url, data=data, method=method, headers=hd)
    try:
        with opener.open(r, timeout=60) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages.json?limit=250&fields=id,handle", headers=H)
handles = {p["handle"]: p["id"] for p in json.loads(body)["pages"]}
print("handles", len(handles))

WANT = ["sofa-sizes", "dining-table-sizes", "dining-chair-pullout", "bedroom-circulation",
        "furniture-clearance-dimensions", "open-data", "cite-reewii-open-data", "about"]
for w in WANT:
    print("  ", w, "OK" if w in handles else "MISSING")

NEW = {"apartment-furniture-clearance-chart": 173693763878, "ada-vs-design-guideline-clearance": 173693796646}

# 1) 修掉错误的 /pages/furniture-clearances
for handle, pid in NEW.items():
    st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages/{pid}.json", headers=H)
    html = json.loads(body)["page"]["body_html"]
    if "/pages/furniture-clearances" not in html:
        print("no bad link:", handle)
        continue
    fixed = html.replace("/pages/furniture-clearances", "/pages/furniture-clearance-dimensions")
    st, body = req("PUT", f"https://{SHOP}/admin/api/{VER}/pages/{pid}.json",
                   {"page": {"id": pid, "body_html": fixed}}, H)
    print("fixed links:", handle, st, fixed.count("/pages/furniture-clearance-dimensions"))

# 2) 回链
LINK_BLOCK = (
    '  <p class="rw-d-related-link">Spelled out for apartments: '
    '<a href="/pages/apartment-furniture-clearance-chart">the apartment clearance chart</a> &middot; '
    '<a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline, item by item</a>.</p>\n'
)
for handle in ["furniture-clearance-dimensions", "bedroom-circulation"]:
    pid = handles[handle]
    st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages/{pid}.json", headers=H)
    html = json.loads(body)["page"]["body_html"]
    if "apartment-furniture-clearance-chart" in html:
        print("SKIP link", handle)
        continue
    bak = os.path.join(ROOT, "dist", "shopify-backup", "page-%s.html.bak" % handle)
    os.makedirs(os.path.dirname(bak), exist_ok=True)
    io.open(bak, "w", encoding="utf-8", newline="").write(html)
    i = html.find('<p class="rw-d-mirrors">')
    new = (html[:i] + LINK_BLOCK + html[i:]) if i > 0 else html.replace("</div>", LINK_BLOCK + "</div>")
    st, body = req("PUT", f"https://{SHOP}/admin/api/{VER}/pages/{pid}.json",
                   {"page": {"id": pid, "body_html": new}}, H)
    print("link", handle, st, len(html), "->", len(new))
