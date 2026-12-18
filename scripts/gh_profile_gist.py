import json, os, csv, base64, urllib.request, urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
raw = open(os.path.join(ROOT, ".gh_cred.txt"), encoding="utf-8-sig").read()
f = dict(l.split("=", 1) for l in raw.splitlines() if "=" in l)
USER, TOKEN = f["username"].strip(), f["password"].strip()
proxy = "http://127.0.0.1:7890"

def call(method, path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request("https://api.github.com" + path, data=data, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode(f"{USER}:{TOKEN}".encode()).decode())
    req.add_header("Accept", "application/vnd.github+json")
    req.add_header("User-Agent", "reewii-agent")
    if data:
        req.add_header("Content-Type", "application/json")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({"http": proxy, "https": proxy}))
    try:
        with opener.open(req, timeout=60) as r:
            b = r.read().decode()
            return r.status, (json.loads(b) if b.strip() else {})
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:300]

# ---------- 1. profile repo ----------
profile_md = """### ReeWii

Open furniture data for US rooms. 24 tables, 275 rows, and every row carries the code, standard,
industry chart or editorial rule it came from - so a number can be checked instead of trusted.

- Data portal and field dictionaries: https://reewii.com/pages/open-data
- Repository (CSV + JSON + validator): https://github.com/REEWII-hub/reewii-open-data
- Static explorer: https://reewii-hub.github.io/reewii-open-data/
- Harvard Dataverse: https://doi.org/10.7910/DVN/QESCI5
- Zenodo: https://doi.org/10.5281/zenodo.25290889
- Kaggle: https://www.kaggle.com/datasets/reewiishop/reewii-open-data

Licence: CC BY 4.0. Published by ReeWii (TREELEN INTERNATIONAL LIMITED), Hong Kong.
"""

st, body = call("GET", "/repos/REEWII-hub/REEWII-hub")
if st == 404:
    st, body = call("POST", "/user/repos", {
        "name": "REEWII-hub",
        "description": "ReeWii - open furniture dimension and clearance data for US rooms",
        "homepage": "https://reewii.com/pages/open-data",
        "private": False,
        "auto_init": True,
    })
    print("profile repo created:", st, body.get("full_name") if st == 201 else body)
else:
    print("profile repo exists:", st, body.get("full_name") if st == 200 else body)

st, cur = call("GET", "/repos/REEWII-hub/REEWII-hub/contents/README.md")
sha = cur.get("sha") if st == 200 and isinstance(cur, dict) else None
payload = {"message": "profile: ReeWii open data links", "content": base64.b64encode(profile_md.encode()).decode()}
if sha:
    payload["sha"] = sha
st, r = call("PUT", "/repos/REEWII-hub/REEWII-hub/contents/README.md", payload)
print("profile README:", st, r.get("commit", {}).get("sha", r) if st in (200, 201) else r)

# ---------- 2. gists ----------
def read_rows(key):
    with open(os.path.join(ROOT, "data", key + ".csv"), encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

def md_table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for r in rows:
        out.append("| " + " | ".join((r.get(c) or "-").replace("|", "/") for c in cols) + " |")
    return "\n".join(out)

clear_rows = read_rows("furniture-clearances")[:12]
matt_rows = read_rows("mattress-sizes")
aisle_rows = read_rows("kitchen-island-aisle")[:8]

g1 = """# US furniture clearance cheat sheet

The numbers below are the ones that decide whether a room actually works after the furniture arrives.
All values in inches, residential use unless the constraint says otherwise.

""" + md_table(clear_rows, ["id", "item", "dimension_type", "min_value", "recommended_value", "unit", "source_type"]) + """

## How to read it

- `min_value` is the floor below which the piece stops working (a drawer hits the bed, a wheelchair cannot turn).
- `recommended_value` is what designers plan with when the room allows it.
- `source_type` says where the number came from: `ada_code`, `regulation`, `published_standard`,
  `industry_standard`, `furniture_guidance` or `reewii_constant`.

Full 24 tables, field dictionaries and worked examples: https://reewii.com/pages/furniture-clearance-dimensions

ReeWii Open Data, CC BY 4.0.
"""

g2 = """# Mattress sizes and the room each one needs

A mattress size chart tells you the slab. It does not tell you whether the room still has a walkway
once the slab is on a frame.

""" + md_table(matt_rows, ["id", "item", "dimension_type", "min_value", "recommended_value", "unit"]) + """

## The part people forget

Leave 24 in of walkway on the open side of the bed, and 36 in on the route that connects the door to the far wall.
A queen in a 10 x 10 ft room fits - the walkways are what fail.

Source tables and definitions: https://reewii.com/pages/mattress-size-room-fit

ReeWii Open Data, CC BY 4.0.
"""

g3 = """# Kitchen island aisle widths, in one table

An island adds storage and takes floor. The aisle is the trade.

""" + md_table(aisle_rows, ["id", "item", "dimension_type", "min_value", "recommended_value", "unit", "source_type"]) + """

## Rule of thumb

- 42 in between island and run when one person cooks and someone walks past.
- 48 in when two people work at the same counter.
- Below 36 in the dishwasher door and the oven door start fighting each other.

Full table with sources: https://reewii.com/pages/kitchen-island-aisle-clearance

ReeWii Open Data, CC BY 4.0.
"""

gists = [
    ("US furniture clearance cheat sheet (inches, with sources)", "furniture-clearance-cheat-sheet.md", g1),
    ("Mattress sizes and the room each one needs", "mattress-sizes-and-room-fit.md", g2),
    ("Kitchen island aisle widths, in one table", "kitchen-island-aisle.md", g3),
]
for desc, fname, content in gists:
    st, r = call("POST", "/gists", {"description": desc, "public": True, "files": {fname: {"content": content}}})
    print("gist:", st, r.get("html_url") if st == 201 else r)
