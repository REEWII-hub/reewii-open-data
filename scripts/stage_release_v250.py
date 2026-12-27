# -*- utf-8 -*-
"""Stage data release v2.5.0: patch README / CITATION / SOURCES, bump Zenodo metadata, build the zip."""
import io, json, os, re, zipfile

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
NEWV = "2.5.0"
ROWS = "331"
COLS = "496"
NEWROWS = 44


def rd(p):
    return io.open(os.path.join(ROOT, p), encoding="utf-8").read()


def wr(p, s):
    io.open(os.path.join(ROOT, p), "w", encoding="utf-8", newline="").write(s)


# ---- README
t = rd("README.md")
t = t.replace("data v2.4.0 · 25 tables, 287 rows", "data v2.5.0 · 28 tables, 331 rows")
t = t.replace("ReeWii Open Data: 25 US furniture sizing and clearance datasets* (v2.4.0)",
              "ReeWii Open Data: 28 US furniture sizing and clearance datasets* (v2.5.0)")
t = t.replace("25 machine-readable tables (287 rows)", "28 machine-readable tables (331 rows)")
t = t.replace("`data/` contains 25 CSV files", "`data/` contains 28 CSV files")
if "Release **v2.5.0**" not in t:
    t = t.replace("- Release **v2.4.0**",
                  "- Release **v2.5.0** — 28 tables, 331 rows (sectional sofa depth, bunk bed clearance and "
                  "outdoor cover size added, deposited on Zenodo)\n- Release **v2.4.0**")
wr("README.md", t)
print("README ok", "28 tables" in t)

# ---- CITATION
c = rd("CITATION.cff")
c = c.replace("Twenty-five interoperating datasets", "Twenty-eight interoperating datasets")
c = c.replace("laundry appliance clearance, and lighting placement heights.",
              "laundry appliance clearance, lighting placement heights, sectional sofa depth, bunk bed "
              "clearance, and outdoor furniture cover size.")
c = re.sub(r"^version: .*$", "version: " + NEWV, c, flags=re.M)
c = re.sub(r'^date-released: .*$', 'date-released: "2026-12-27"', c, flags=re.M)
# the deposited copy cites the concept DOI only; the version DOI is added to the repo copy after publish
c = re.sub(r'  - type: doi\n    value: 10\.5281/zenodo\.25448057\n    description: "Version DOI for data release v2\.4\.0 \(25 tables, 287 rows\)\."\n',
           "", c)
wr("CITATION.cff", c)
print("CITATION v", NEWV in c, "| old version DOI removed", "25448057" not in c)

# ---- SOURCES changelog
s = rd("SOURCES.md")
rows = [
    "| 1.0.0 | 2026-12-27 | Sectional sofa depth: first release, 14 rows (14 industry_standard for the seat, back "
    "and chaise depth bands; the 14-18 in coffee-table gap and 28-36 in walkway come from the ReeWii editorial "
    "rule carried in fit_rule_source) |",
    "| 1.0.0 | 2026-12-27 | Bunk bed clearance: first release, 14 rows (5 standard_body against 16 CFR 1213 for "
    "the 5 in guardrail, the ladder and the 3.5-9 in entrapment band; 9 industry_standard for the 27-30 in bunk "
    "gap and the 30-36 in ceiling gap) |",
    "| 1.0.0 | 2026-12-27 | Outdoor cover size: first release, 16 rows (16 industry_standard for the 1-2 in "
    "slack-per-side fit rule, the 2 in drop and the 6 in loose limit published by US cover makers) |",
]
if "Sectional sofa depth: first release" not in s:
    s = s.rstrip("\n") + "\n" + "\n".join(rows) + "\n"
wr("SOURCES.md", s)
print("SOURCES rows appended")

# ---- Zenodo metadata
mp = os.path.join(ROOT, "dist", "zenodo-metadata.json")
m = json.loads(io.open(mp, encoding="utf-8").read())
md = m["metadata"]
md["version"] = NEWV
md["publication_date"] = "2026-12-27"
md["title"] = "ReeWii Open Data: 28 US furniture sizing and clearance datasets (v2.5.0)"
md["description"] = md["description"].replace("25 interoperating tables (287 rows)",
                                              "28 interoperating tables (331 rows)")
for rel in md.get("related_identifiers", []):
    if rel.get("relation") == "isVersionOf":
        rel["identifier"] = "https://github.com/REEWII-hub/reewii-open-data/releases/tag/v" + NEWV
if "sectional sofa depth" not in md["description"]:
    md["description"] += ("<p><strong>New in v2.5.0:</strong> three tables — sectional sofa depth (14 rows, room "
                          "depth arithmetic for 32-44 in bodies and 58-65 in chaises), bunk bed clearance (14 rows "
                          "checked against 16 CFR 1213 and the 27-30 in sit-up gap), and outdoor cover size (16 "
                          "rows on the 1-2 in slack-per-side fit rule). 28 tables, 331 rows, 496 columns.</p>")
io.open(mp, "w", encoding="utf-8").write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
print("metadata v", md["version"], "| title", md["title"][:60])
io.open(os.path.join(ROOT, "dist", "zenodo-version.txt"), "w", encoding="utf-8").write(NEWV + "\n")

# ---- zip
zp = os.path.join(ROOT, "dist", "reewii-open-data-v%s.zip" % NEWV)
keys = [d["key"] for d in json.loads(rd("datasets.json"))["datasets"]]
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for k in keys:
        for ext in ("csv", "json"):
            z.write(os.path.join(ROOT, "data", "%s.%s" % (k, ext)), "data/%s.%s" % (k, ext))
    for f in ("CITATION.cff", "datasets.json", "LICENSE", "README.md", "SOURCES.md"):
        z.write(os.path.join(ROOT, f), f)
print("zip", os.path.basename(zp), "%.0f KB" % (os.path.getsize(zp) / 1024), "| entries", 2 * len(keys) + 5)
