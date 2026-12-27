#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Insert a sitewide footer strip linking the Reewii data pages (internal linking fix).

Why: GSC URL Inspection on /pages/mattress-sizes reported "no referring sitemap" and
"no referring page" - the 25 data pages are effectively orphaned. A sitewide footer
strip gives every page a link into the data hub plus 7 high-value tables.

Idempotent: skips if the marker is already present. Dry run by default; --apply writes.
"""
import json
import ssl
import sys
import urllib.parse
import urllib.request

ENV = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env"
PROXY = "http://127.0.0.1:7890"
THEME = "192958988582"
MARKER = "rw-data-strip"

BLOCK = """
{%- comment -%} Reewii furniture data strip: sitewide internal links to the data pages {%- endcomment -%}
<nav class="rw-data-strip" aria-label="Furniture size data">
  <div style="max-width:1200px;margin:0 auto;padding:16px 20px 22px;font-size:12px;line-height:1.9;color:#6d6a66;border-top:1px solid #e7e2da;text-align:center">
    <span style="font-weight:600;color:#3c3a37">Furniture size data:</span>
    <a href="/pages/open-data" style="color:#6d6a66;text-decoration:none;border-bottom:1px solid #d8d2c8">All 24 sizing tables</a> &nbsp;&middot;&nbsp;
    <a href="/pages/mattress-sizes" style="color:#6d6a66;text-decoration:none">Mattress sizes</a> &nbsp;&middot;&nbsp;
    <a href="/pages/sofa-sizes" style="color:#6d6a66;text-decoration:none">Sofa sizes</a> &nbsp;&middot;&nbsp;
    <a href="/pages/dining-table-sizes" style="color:#6d6a66;text-decoration:none">Dining table sizes</a> &nbsp;&middot;&nbsp;
    <a href="/pages/rug-sizes" style="color:#6d6a66;text-decoration:none">Rug sizes</a> &nbsp;&middot;&nbsp;
    <a href="/pages/tv-size-viewing-distance" style="color:#6d6a66;text-decoration:none">TV viewing distance</a> &nbsp;&middot;&nbsp;
    <a href="/pages/kitchen-island-aisle-width" style="color:#6d6a66;text-decoration:none">Kitchen aisle width</a> &nbsp;&middot;&nbsp;
    <a href="/pages/coffee-table-sizes" style="color:#6d6a66;text-decoration:none">Coffee table sizes</a>
  </div>
</nav>
"""


def load_env(path):
    d = {}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


env = load_env(ENV)
shop, ver = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"]
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
op = urllib.request.build_opener(
    urllib.request.ProxyHandler({"http": PROXY, "https": PROXY}),
    urllib.request.HTTPSHandler(context=ctx),
)
body = urllib.parse.urlencode({
    "grant_type": "client_credentials",
    "client_id": env["SHOPIFY_CLIENT_ID"],
    "client_secret": env["SHOPIFY_CLIENT_SECRET"],
}).encode()
tok = json.loads(op.open(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % shop, data=body,
    headers={"Content-Type": "application/x-www-form-urlencoded"}), timeout=60).read())["access_token"]


def req(method, path, payload=None):
    url = "https://%s/admin/api/%s/%s" % (shop, ver, path)
    data = json.dumps(payload).encode() if payload is not None else None
    r = urllib.request.Request(url, data=data, method=method,
                               headers={"X-Shopify-Access-Token": tok,
                                        "Content-Type": "application/json"})
    with op.open(r, timeout=90) as resp:
        return json.loads(resp.read().decode())


src = req("GET", "themes/%s/assets.json?asset[key]=layout/theme.liquid" % THEME)["asset"]["value"]
if MARKER in src:
    print("already present, nothing to do")
    sys.exit(0)

lines = src.split("\n")
idx = None
for i, l in enumerate(lines):
    if "footer-group" in l:
        idx = i
if idx is None:
    raise SystemExit("footer-group line not found")

print("inserting after line %d: %s" % (idx + 1, lines[idx].strip()[:80]))
new_lines = lines[:idx + 1] + BLOCK.split("\n") + lines[idx + 1:]
out = "\n".join(new_lines)
print("theme.liquid %d -> %d bytes" % (len(src.encode()), len(out.encode())))

if "--apply" not in sys.argv:
    print("(dry run; add --apply to write)")
    sys.exit(0)

res = req("PUT", "themes/%s/assets.json" % THEME,
          {"asset": {"key": "layout/theme.liquid", "value": out}})
print("written, updated_at:", res["asset"].get("updated_at"))
