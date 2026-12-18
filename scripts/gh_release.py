import json, os, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = dict(l.split("=", 1) for l in open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read().splitlines() if "=" in l)
U, T = f["username"].strip(), f["password"].strip()
REPO = "REEWII-hub/reewii-open-data"
proxy = "http://127.0.0.1:7890"

def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request("https://api.github.com" + path, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{U}:{T}".encode()).decode())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "reewii-agent")
    if data:
        req.add_header("Content-Type", "application/json")
    op = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with op.open(req, timeout=40) as r:
            b = r.read().decode()
            return r.status, (json.loads(b) if b.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

body = """24 tables, 275 rows. Every row carries `source_type`, `source_ref`, `source_url` and `last_verified`,
so each number can be traced to the code, standard, industry chart or editorial rule behind it.

**What is in this release**

- `data/*.csv` - 24 tables, unchanged column schemas
- `docs/` - static browser for the same tables, published at https://reewii-hub.github.io/reewii-open-data/
- Field dictionaries per table on https://reewii.com/pages/open-data

**Tables**

furniture clearances, mattress sizes, sofa seat and room fit, dining table room, wardrobe and closet depth,
rug size and room fit, coffee table room, TV viewing distance, kitchen island aisle, desk chair clearance,
bookshelf depth, curtain rod length, dresser clearance, nightstand height, sideboard depth, wall art height,
doorway and stair clearance, bar stool height, bedroom circulation, bathroom vanity clearance, crib clearance,
dining chair pullout, laundry clearance, closet aisle.

**Cite as**

ReeWii Open Data (2026). Furniture dimension and clearance tables for US rooms. CC BY 4.0.
https://reewii.com/pages/open-data
"""

st, r = call("POST", f"/repos/{REPO}/releases", {
    "tag_name": "v2.3.0",
    "target_commitish": "main",
    "name": "v2.3.0 - static explorer + 24 tables documented",
    "body": body,
    "draft": False,
    "prerelease": False,
})
print("release:", st, r.get("html_url") if st == 201 else r)

print("== candidate awesome lists ==")
for q in ["awesome+furniture+in:name", "awesome+interior+design+in:name", "awesome+home+automation+in:name+stars:>1000"]:
    st, r = call("GET", f"/search/repositories?q={q}&sort=stars&per_page=5")
    if st == 200:
        print(f"[{q}] total={r.get('total_count')}")
        for it in r.get("items", [])[:5]:
            print(f"   {it['full_name']:<45} stars={it['stargazers_count']:<7} archived={it['archived']}")
    else:
        print(q, st, r)
