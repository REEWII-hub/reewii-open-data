# -*- coding: utf-8 -*-
"""把 v2.4.0（25 表 / 287 行，含照明表）同步进 GitHub 数据仓库工作副本。"""
import csv, io, json, os, shutil

SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"

# 1. CSV + JSON
shutil.copyfile(os.path.join(SRC, "data", "lighting-placement.csv"), os.path.join(REPO, "data", "lighting-placement.csv"))
rows = list(csv.DictReader(io.open(os.path.join(SRC, "data", "lighting-placement.csv"), encoding="utf-8")))
ds = json.load(io.open(os.path.join(SRC, "datasets.json"), encoding="utf-8-sig"))
entry = [d for d in ds["datasets"] if d["key"] == "lighting-placement"][0]
fields = list(rows[0].keys())
data = []
for r in rows:
    o = {}
    for f in fields:
        v = r[f]
        if f in entry["numeric"]:
            o[f] = float(v) if v not in ("", None) else None
        else:
            o[f] = v
    data.append(o)
out = {
    "name": entry["name"], "version": "1.0.0", "license": "CC-BY-4.0",
    "publisher": {"name": "ReeWii", "url": "https://reewii.com"},
    "homepage": entry["homepage"],
    "repository": "https://github.com/REEWII-hub/reewii-open-data",
    "generated_at": "2026-12-20",
    "row_count": len(data),
    "fields": fields,
    "source_types": entry["source_types"],
    "data": data,
}
io.open(os.path.join(REPO, "data", "lighting-placement.json"), "w", encoding="utf-8", newline="\n").write(
    json.dumps(out, ensure_ascii=False, indent=2))
print("json rows", len(data), "fields", len(fields))

# 2. datasets.json
shutil.copyfile(os.path.join(SRC, "datasets.json"), os.path.join(REPO, "datasets.json"))
print("datasets.json 25 entries:", len(json.load(io.open(os.path.join(REPO, "datasets.json"), encoding="utf-8-sig"))["datasets"]))

# 3. README / CITATION.cff
REPS_README = [
    ("data v2.2.0 (catalogue release v2.3.0) · 24 tables, 275 rows",
     "data v2.4.0 · 25 tables, 287 rows"),
    ('*ReeWii Open Data: 24 US furniture sizing and clearance datasets* (v2.2.0)',
     '*ReeWii Open Data: 25 US furniture sizing and clearance datasets* (v2.4.0)'),
    ("Version-specific DOI for this data: 10.5281/zenodo.25290889",
     "Version-specific DOI for v2.4.0: 10.5281/zenodo.25448057 (v2.2.0, 24 tables: 10.5281/zenodo.25290889 — superseded)"),
    ("24 machine-readable tables (275 rows)", "25 machine-readable tables (287 rows)"),
    ("`sizing/` contains 24 CSV files", "`data/` contains 25 CSV files"),
    ("- Catalogue release **v2.3.0** — 24 tables, 275 rows (documentation-only bump over v2.2.0)",
     "- Release **v2.4.0** — 25 tables, 287 rows (lighting placement table added, deposited on Zenodo)"),
    ("- Data release **v2.2.0** — the numbers above, last verified 2026-12-16",
     "- Data release **v2.4.0** — the numbers above, last verified 2026-12-20"),
    ("- Version DOI for v2.2.0: 10.5281/zenodo.25290889",
     "- Version DOI for v2.4.0: 10.5281/zenodo.25448057"),
]
p = os.path.join(REPO, "README.md")
txt = io.open(p, encoding="utf-8").read()
miss = [a[:45] for a, _ in REPS_README if a not in txt]
for a, b in REPS_README:
    txt = txt.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(txt)
print("README missed:", miss)

p = os.path.join(REPO, "CITATION.cff")
c = io.open(p, encoding="utf-8").read()
c = c.replace("Twenty-four interoperating datasets", "Twenty-five interoperating datasets")
c = c.replace("laundry appliance clearance. Every row", "laundry appliance clearance, and lighting placement heights. Every row")
c = c.replace("version: 2.2.0", "version: 2.4.0")
c = c.replace('date-released: "2026-12-16"', 'date-released: "2026-12-20"')
io.open(p, "w", encoding="utf-8", newline="\n").write(c)
print("CITATION version 2.4.0:", "version: 2.4.0" in c)

# 4. 仓库根 llms.txt 用线上同一份
live = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data\dist\llms-live.txt"
if os.path.exists(live):
    txt = io.open(live, encoding="utf-8").read()
    if "25448057" in txt:
        io.open(os.path.join(REPO, "llms.txt"), "w", encoding="utf-8", newline="\n").write(txt)
        print("llms.txt synced", len(txt), "chars")
    else:
        print("llms-live stale, skipped")
