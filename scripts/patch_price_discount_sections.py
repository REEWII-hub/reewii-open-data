# -*- coding: utf-8 -*-
"""Patch the two custom sections that printed a bare price so they show the
compare-at strike-through and the -X% off, matching PDP / product-card behaviour."""
import http.client, io, json, ssl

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
    r = C.getresponse()
    return json.loads(r.read().decode())["asset"].get("value") or ""


def put_asset(k, v):
    payload = json.dumps({"asset": {"key": k, "value": v}}).encode()
    C.request("PUT", "/admin/api/%s/themes/%s/assets.json" % (API, THEME), headers=H, body=payload)
    r = C.getresponse(); body = r.read()
    return r.status, body[:160]


# ---------- 1. fall-product-row ----------
K1 = "sections/fall-product-row.liquid"
v = get_asset(K1)
io.open(OUT + r"\fall-product-row.liquid.bak", "w", encoding="utf-8").write(v)
OLD1 = '            <span class="fprow__price">{{ prod.price | money }}</span>'
NEW1 = ('            {%- comment -%} RW-PRICE-DISCOUNT: 与 PDP 同口径显示划线价和折扣 {%- endcomment -%}\n'
        '            <span class="fprow__price">{{ prod.price | money }}'
        '{% if prod.compare_at_price > prod.price %}'
        ' <s class="fprow__was">{{ prod.compare_at_price | money }}</s>'
        ' <span class="fprow__off">-{{ prod.compare_at_price | minus: prod.price | times: 100 | divided_by: prod.compare_at_price | round }}%</span>'
        '{% endif %}</span>')
CSS_ANCHOR1 = """  #FallProductRow-{{ section.id }} .fprow__price {
    font-size: 1.4rem;
    font-weight: 700;
    color: #8b5a2b;
  }"""
CSS_NEW1 = CSS_ANCHOR1 + """

  #FallProductRow-{{ section.id }} .fprow__was {
    font-size: 1.1rem;
    font-weight: 500;
    color: #a08d78;
    margin-left: .35rem;
  }

  #FallProductRow-{{ section.id }} .fprow__off {
    font-size: 1.05rem;
    font-weight: 700;
    color: #b3261e;
    margin-left: .3rem;
  }"""

if "RW-PRICE-DISCOUNT" in v:
    print(K1, "already patched")
else:
    n1 = v.count(OLD1)
    if n1 != 1:
        print(K1, "ABORT: price markup occurrences =", n1)
    elif CSS_ANCHOR1 not in v:
        print(K1, "ABORT: css anchor missing")
    else:
        v = v.replace(OLD1, NEW1).replace(CSS_ANCHOR1, CSS_NEW1)
        st, body = put_asset(K1, v)
        print(K1, "PUT", st, body[:80])
        io.open(OUT + r"\fall-product-row.liquid.now", "w", encoding="utf-8").write(v)

# ---------- 2. room-collection-hub ----------
K2 = "sections/room-collection-hub.liquid"
v2 = get_asset(K2)
io.open(OUT + r"\room-collection-hub.liquid.bak", "w", encoding="utf-8").write(v2)
OLD2 = """              <span class="rw-price">
                {{ product.price | money }}
              </span>"""
NEW2 = """              {%- comment -%} RW-PRICE-DISCOUNT: 与 PDP 同口径显示划线价和折扣 {%- endcomment -%}
              <span class="rw-price">
                {{ product.price | money }}
                {%- if product.compare_at_price > product.price %}
                  <s class="rw-compare">{{ product.compare_at_price | money }}</s>
                  <span class="rw-off">-{{ product.compare_at_price | minus: product.price | times: 100 | divided_by: product.compare_at_price | round }}%</span>
                {%- endif %}
              </span>"""
CSS_ANCHOR2 = """#rw-hub-{{ section.id }} .rw-price{
  font-weight:700;
  color:var(--b)
}"""
CSS_NEW2 = CSS_ANCHOR2 + """

#rw-hub-{{ section.id }} .rw-off{
  font-size:12px;
  font-weight:700;
  color:#b3261e;
  margin-left:4px
}"""

if "RW-PRICE-DISCOUNT" in v2:
    print(K2, "already patched")
else:
    n2 = v2.count(OLD2)
    print(K2, "price blocks found:", n2)
    if n2 == 0:
        print(K2, "ABORT: markup not found")
    else:
        v2 = v2.replace(OLD2, NEW2)
        if CSS_ANCHOR2 in v2:
            v2 = v2.replace(CSS_ANCHOR2, CSS_NEW2)
            print(K2, "css added")
        else:
            print(K2, "WARN: css anchor missing, styles skipped")
        st, body = put_asset(K2, v2)
        print(K2, "PUT", st, body[:80])
        io.open(OUT + r"\room-collection-hub.liquid.now", "w", encoding="utf-8").write(v2)
