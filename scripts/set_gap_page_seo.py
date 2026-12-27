# -*- coding: utf-8 -*-
"""给两个新页设 SEO title/description metafield，并在两个既有数据页里挂内链"""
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

SEO = {
    173693763878: ("Apartment Furniture Clearance Chart (Studio, 1-Bed, 2-Bed)",
                   "Apartment clearance chart: 36 in walkable route, 24 in past a bed, and which bed fits a 10x10 room. Rows from ReeWii Open Data v2.2.0."),
    173693796646: ("ADA vs Design Guideline Clearance: Where the Numbers Differ",
                   "ADA wants 36 in for a route; residential guidance accepts 24 in past a bed. Item-by-item comparison with source row ids. v2.2.0, CC BY 4.0."),
}

for pid, (ttl, desc) in SEO.items():
    for key, val in (("title_tag", ttl), ("description_tag", desc)):
        st, body = req("POST", f"https://{SHOP}/admin/api/{VER}/pages/{pid}/metafields.json",
                       {"metafield": {"namespace": "global", "key": key, "value": val, "type": "single_line_text_field"}}, H)
        print("mf", pid, key, st, len(val))

# --- 内链：furniture-clearances / bedroom-circulation ---
LINK_BLOCK = (
    '  <p class="rw-d-related-link">Spelled out for apartments: '
    '<a href="/pages/apartment-furniture-clearance-chart">the apartment clearance chart</a> &middot; '
    '<a href="/pages/ada-vs-design-guideline-clearance">ADA vs design guideline, item by item</a>.</p>\n'
)
TARGETS = ["furniture-clearances", "bedroom-circulation"]
os.makedirs(os.path.join(ROOT, "dist", "shopify-backup"), exist_ok=True)
for handle in TARGETS:
    st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/pages.json?handle={handle}&fields=id,handle,body_html", headers=H)
    page = json.loads(body)["pages"][0]
    pid, html = page["id"], page["body_html"]
    if "apartment-furniture-clearance-chart" in html:
        print("SKIP link", handle)
        continue
    bak = os.path.join(ROOT, "dist", "shopify-backup", "page-%s.html.bak" % handle)
    io.open(bak, "w", encoding="utf-8", newline="").write(html)
    i = html.find('<p class="rw-d-mirrors">')
    new = (html[:i] + LINK_BLOCK + html[i:]) if i > 0 else html.replace("</div>", LINK_BLOCK + "</div>")
    st, body = req("PUT", f"https://{SHOP}/admin/api/{VER}/pages/{pid}.json",
                   {"page": {"id": pid, "body_html": new}}, H)
    print("link", handle, st, len(html), "->", len(new))
