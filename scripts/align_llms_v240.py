# -*- coding: utf-8 -*-
"""把 /llms.txt（主题内 llms 模板）升到 v2.4.0：25 tables / 287 rows / DOI 25448057，并补照明页。
用法：inspect | apply"""
import io, json, sys, urllib.parse, urllib.request

env = {}
for l in io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-seo\.env", encoding="utf-8-sig").read().splitlines():
    l = l.strip().lstrip("\ufeff")
    if "=" in l and not l.startswith("#"):
        k, v = l.split("=", 1)
        env[k.strip().strip('"').strip("'")] = v.strip().strip('"').strip("'")
SHOP, VER, THEME = env["SHOPIFY_SHOP"], env["SHOPIFY_API_VERSION"], env["SHOPIFY_THEME_ID"]
num = THEME.rsplit("/", 1)[-1]
b = urllib.parse.urlencode({"grant_type": "client_credentials", "client_id": env["SHOPIFY_CLIENT_ID"],
                            "client_secret": env["SHOPIFY_CLIENT_SECRET"]}).encode()
TOK = json.loads(urllib.request.urlopen(urllib.request.Request(
    "https://%s/admin/oauth/access_token" % SHOP, data=b), timeout=40).read())["access_token"]
RH = {"X-Shopify-Access-Token": TOK, "Content-Type": "application/json"}
API = "https://%s/admin/api/%s" % (SHOP, VER)


def rest(path, method="GET", payload=None):
    data = json.dumps(payload).encode() if payload else None
    r = urllib.request.urlopen(urllib.request.Request(API + path, data=data, headers=RH, method=method), timeout=180)
    raw = r.read()
    return json.loads(raw) if raw else {}


keys = [a["key"] for a in rest("/themes/%s/assets.json" % num)["assets"]]
hits = [k for k in keys if "llms" in k.lower() or "agents.md" in k.lower()]
print("candidate assets:", hits)
key = [k for k in hits if k.endswith("llms.txt.liquid")] or [k for k in hits if k.startswith("templates/llms")]
if not key:
    raise SystemExit("no llms template found")
key = key[0]
src = rest("/themes/%s/assets.json?asset[key]=%s" % (num, urllib.parse.quote(key)))["asset"]["value"]
print(key, len(src), "chars")

MODE = sys.argv[1] if len(sys.argv) > 1 else "inspect"
if MODE == "inspect":
    for i, line in enumerate(src.splitlines(), 1):
        if any(t in line for t in ("2.2.0", "2.3.0", "24 tables", "275 rows", "24 datasets", "24 US furniture", "eight releases", "all 24")):
            print("%4d %s" % (i, line[:230]))
    raise SystemExit

REPS = [
    ("today the catalogue release v2.3.0, whose data is v2.2.0 — 24 tables, 275 rows, CC BY 4.0. If a journal insists "
     "on a version-specific DOI, cite `10.5281/zenodo.25290889` (v2.2.0).",
     "today release v2.4.0 — 25 tables, 287 rows, CC BY 4.0. If a journal insists on a version-specific DOI, cite "
     "`10.5281/zenodo.25448057` (v2.4.0)."),
    ("| v2.2.0 | 2026-12-15 | 24 | 275 | `10.5281/zenodo.25290889` + concept `10.5281/zenodo.25243603` |",
     "| v2.2.0 | 2026-12-15 | 24 | 275 | `10.5281/zenodo.25290889` — superseded by v2.4.0 |"),
    ("| v2.3.0 | 2026-12-17 | 24 | 275 | documentation only, same data as v2.2.0 |",
     "| v2.3.0 | 2026-12-17 | 24 | 275 | documentation only, same data as v2.2.0 |\n"
     "| v2.4.0 | 2026-12-20 | 25 | 287 | lighting placement table added; `10.5281/zenodo.25448057` + concept `10.5281/zenodo.25243603` |"),
    ('Cite as: ReeWii. "24 US furniture sizing and clearance datasets," v2.2.0. Zenodo (2026). '
     'https://doi.org/10.5281/zenodo.25290889. CC BY 4.0.',
     'Cite as: ReeWii. "ReeWii Open Data: 25 US furniture sizing and clearance datasets," v2.4.0. Zenodo (2026). '
     'https://doi.org/10.5281/zenodo.25448057. CC BY 4.0.'),
    ("one-line, BibTeX, APA, MLA and Chicago strings for the catalog and for each of the 24 datasets",
     "one-line, BibTeX, APA, MLA and Chicago strings for the catalog and for each of the 25 datasets"),
    ("eight releases from 4 tables / 54 rows (v1.0.0, 2026-12-15) to 24 tables / 275 rows (v2.3.0, 2026-12-17). The DOI "
     "deposit is v2.2.0 with the same 24 tables and 275 rows; v2.3.0 added documentation only. Each dataset page "
     "versions independently and all 24 are still at 1.0.0.",
     "nine releases from 4 tables / 54 rows (v1.0.0, 2026-12-15) to 25 tables / 287 rows (v2.4.0, 2026-12-20). The DOI "
     "deposit is v2.4.0 with the same 25 tables and 287 rows. Each dataset page versions independently and all 25 are "
     "still at 1.0.0."),
    ("Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0)",
     "Harvard Dataverse `10.7910/DVN/QESCI5` (24 tables, 275 rows, v2.2.0 — not yet refreshed to v2.4.0)"),
]
missing = [o[:50] for o, _ in REPS if o not in src]
print("missing anchors:", missing)
out = src
for o, n in REPS:
    out = out.replace(o, n, 1)
# 补照明数据页链接（若无）
if "lighting-placement" not in out:
    anchor = "[Release history](https://reewii.com/pages/open-data-changelog)"
    line = ("[Lighting placement](https://reewii.com/pages/lighting-placement) — 12-row table for pendant, sconce, "
            "downlight and picture-light heights, every row carrying the published guide it came from. Part of "
            "v2.4.0.\n\n")
    if anchor in out:
        out = out.replace(anchor, line + anchor, 1)
        print("added lighting link")
print("chars %d -> %d" % (len(src), len(out)))
rest("/themes/%s/assets.json" % num, method="PUT", payload={"asset": {"key": key, "value": out}})
print("PUT ok")
