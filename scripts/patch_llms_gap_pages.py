# -*- coding: utf-8 -*-
"""在 llms.txt 源模板里补两个新页（Decision pages 第 4、5 条 + 引用串），再 PUT 回主题"""
import io, json, os, shutil, urllib.parse, urllib.request

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
ENV = {}
for line in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    line = line.strip().lstrip("\ufeff")
    if "=" in line and not line.startswith("#"):
        k, v = line.split("=", 1)
        ENV[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, TID = ENV["SHOPIFY_SHOP"], ENV["SHOPIFY_API_VERSION"], ENV["SHOPIFY_THEME_ID"].split("/")[-1]
proxy = "http://127.0.0.1:7890"
op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))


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
    with op.open(r, timeout=90) as resp:
        return resp.status, resp.read().decode()


st, body = req("POST", f"https://{SHOP}/admin/oauth/access_token",
               {"client_id": ENV["SHOPIFY_CLIENT_ID"], "client_secret": ENV["SHOPIFY_CLIENT_SECRET"],
                "grant_type": "client_credentials"}, form=True)
H = {"X-Shopify-Access-Token": json.loads(body)["access_token"]}
KEY = "templates/agents.md.liquid"

st, body = req("GET", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json?asset[key]={KEY}", headers=H)
val = json.loads(body)["asset"]["value"]
shutil.copyfile(os.path.join(ROOT, "dist", "agents_live_2026-12-20.liquid"),
                os.path.join(ROOT, "dist", "agents_before_gap_pages.liquid"))

if "apartment-furniture-clearance-chart" in val:
    print("already patched")
    raise SystemExit(0)

ANCHOR = "Repository (all files, full history): [REEWII-hub/reewii-open-data]"
ADD_ITEMS = """4. [What furniture fits in a studio, a 1-bed and a 2-bed?](https://reewii.com/pages/apartment-furniture-clearance-chart)
   Two widths decide the plan: 36 in for a walkable route (ADA 2010 Standards 403.5.1) and 24 in to squeeze past a bed (row R01). A 10 x 10 ft room takes a full bed with 18 in to spare (R15) and a twin with 34 in (R09), but a king needs 124 in of width against the 120 in available (R13), and a queen with 36 in aisles on both sides needs 132 x 116 in (R14).

5. [ADA clearance vs design guideline: where do the numbers differ?](https://reewii.com/pages/ada-vs-design-guideline-clearance)
   By 12 in on the same wall: 36 in is the accessible route (403.5.1), 24 in is the residential minimum beside a bed (R01). The guideline is stricter wherever people carry plates (44 in service aisle against a 36 in route), and the code is stricter on height: a standard 36 in counter sits 2 in above the 34 in maximum for an accessible work surface (B01 vs C06).

"""
i = val.find(ANCHOR)
assert i > 0
val2 = val[:i] + ADD_ITEMS + val[i:]

CITE_ANCHOR = "> ReeWii. \"Will a sofa fit through a 32-inch door?\" (2026-12-16). https://reewii.com/pages/sofa-through-door\n"
assert CITE_ANCHOR in val2
val2 = val2.replace(CITE_ANCHOR, CITE_ANCHOR + "\n> ReeWii. \"Apartment Furniture Clearance Chart\" (2026-12-20). https://reewii.com/pages/apartment-furniture-clearance-chart\n")

io.open(os.path.join(ROOT, "dist", "agents_after_gap_pages.liquid"), "w", encoding="utf-8", newline="").write(val2)
st, body = req("PUT", f"https://{SHOP}/admin/api/{VER}/themes/{TID}/assets.json",
               {"asset": {"key": KEY, "value": val2}}, H)
print("PUT", st, len(val), "->", len(val2))
