# -*- coding: utf-8 -*-
"""Style Hub pages (14 pages, sections/page-style-hub.liquid) render product cards from a
hardcoded `handle~title~price~img` table, so the card price never follows live pricing and
never shows the compare-at strike / -X% that PDP shows.

Patch: look the product up with all_products[handle] and render live title + price +
compare-at + discount; keep the static row only as a fallback when the handle is missing.
"""
import http.client, io, json, re, ssl

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
OUT = ROOT + r"\reewii-open-data\dist"
env = {}
for l in io.open(ROOT + r"\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    if "=" in l:
        k, v = l.split("=", 1); env[k.strip()] = v.strip().strip('"')
SHOP = env["SHOPIFY_SHOP"].replace(".myshopify.com", "") + ".myshopify.com"
API = env["SHOPIFY_API_VERSION"]
THEME = env["SHOPIFY_THEME_ID"].split("/")[-1]
CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
import rwsock; C = rwsock.connect(SHOP, CTX)
b = ("grant_type=client_credentials&client_id=%s&client_secret=%s"
     % (env["SHOPIFY_CLIENT_ID"], env["SHOPIFY_CLIENT_SECRET"])).encode()
C.request("POST", "/admin/oauth/access_token", body=b,
          headers={"Content-Type": "application/x-www-form-urlencoded"})
tok = json.loads(C.getresponse().read().decode())["access_token"]
H = {"X-Shopify-Access-Token": tok, "Content-Type": "application/json"}


def get_asset(k):
    C.request("GET", "/admin/api/%s/themes/%s/assets.json?asset[key]=%s" % (API, THEME, k), headers=H)
    return json.loads(C.getresponse().read().decode())["asset"].get("value") or ""


def put_asset(k, v):
    payload = json.dumps({"asset": {"key": k, "value": v}}).encode()
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H, body=payload)
    r = C.getresponse(); body = r.read()
    return r.status, body[:200]


K = "sections/page-style-hub.liquid"
v = get_asset(K)
io.open(OUT + r"\page-style-hub.liquid.bak", "w", encoding="utf-8").write(v)
print("len before:", len(v))

NEW_BLOCK = """        {%- for pr in st_prods -%}
          {%- assign pf = pr | split: '~' -%}
          {%- if pf[0] == blank -%}{%- continue -%}{%- endif -%}
          {%- assign lpr = all_products[pf[0]] -%}
          {%- comment -%} RW-LIVE-PRICE: 价格/划线价/折扣一律取实时商品数据 {%- endcomment -%}
          <a class="rwst__pcard" href="/products/{{ pf[0] }}">
            <div class="rwst__pimg">
              {%- if lpr != blank and lpr.featured_image -%}
                <img src="{{ lpr.featured_image | image_url: width: 640 }}" width="640" height="640" alt="{{ lpr.title | escape }}" loading="lazy">
              {%- else -%}
                <img src="{{ pf[3] }}" width="640" height="640" alt="{{ pf[1] | escape }}" loading="lazy">
              {%- endif -%}
            </div>
            {%- if lpr != blank -%}
              <p class="rwst__ptitle">{{ lpr.title }}</p>
              <p class="rwst__pprice">{{ lpr.price | money }}{%- if lpr.compare_at_price > lpr.price -%}<s class="rwst__pwas">{{ lpr.compare_at_price | money }}</s><span class="rwst__poff">-{{ lpr.compare_at_price | minus: lpr.price | times: 100 | divided_by: lpr.compare_at_price | round }}%</span>{%- endif -%}</p>
            {%- else -%}
              <p class="rwst__ptitle">{{ pf[1] }}</p>
              <p class="rwst__pprice">{{ pf[2] }}</p>
            {%- endif -%}
          </a>
        {%- endfor -%}"""

CSS_ANCHOR = '  .rwst__pprice { font-size: 15px; font-weight: 700; margin: 0 2px; color: var(--rwst-ink); }'
CSS_NEW = CSS_ANCHOR + """
  .rwst__pwas { font-weight: 500; font-size: 12.5px; color: #8A7D71; text-decoration: line-through; margin-left: 6px; }
  .rwst__poff { font-weight: 700; font-size: 11.5px; color: #B3261E; margin-left: 6px; background: #FDECEA; padding: 1px 6px; border-radius: 999px; vertical-align: 1px; }"""

if "RW-LIVE-PRICE" in v:
    print("already patched")
else:
    pat = re.compile(r"\{%- for pr in st_prods -%\}.*?\{%- endfor -%\}", re.S)
    m = pat.findall(v)
    print("st_prods loops:", len(m))
    if len(m) != 1:
        print("ABORT: unexpected loop count")
    elif CSS_ANCHOR not in v:
        print("ABORT: css anchor missing")
    else:
        v2 = pat.sub(lambda _: NEW_BLOCK, v)
        v2 = v2.replace(CSS_ANCHOR, CSS_NEW)
        st, body = put_asset(K, v2)
        print(K, "PUT", st, body[:150])
        io.open(OUT + r"\page-style-hub.liquid.now", "w", encoding="utf-8").write(v2)
        print("len after:", len(v2))
