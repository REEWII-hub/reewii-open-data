# -*- coding: utf-8 -*-
"""HF 数据集卡与数据文件升到 v2.5.0（README + 3 张新 CSV）。

用法: python scripts/push_hf_v250.py [--apply]
"""
import io, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPLY = "--apply" in sys.argv
VER, NR, DATE = "2.5.0", 331, "2026-12-27"
README = os.path.join(ROOT, "hf", "live-README.md")
s = io.open(README, encoding="utf-8", newline="").read()

REPS = [
    ("version: 2.2.0", "version: %s" % VER),
    ("# ReeWii Open Data \u2014 24 US furniture sizing and clearance datasets",
     "# ReeWii Open Data \u2014 28 US furniture sizing and clearance datasets"),
    ("  - config_name: closet-aisle\n    data_files: data/closet-aisle.csv\n",
     "  - config_name: closet-aisle\n    data_files: data/closet-aisle.csv\n"
     "  - config_name: lighting-placement\n    data_files: data/lighting-placement.csv\n"
     "  - config_name: sectional-sofa-depth\n    data_files: data/sectional-sofa-depth.csv\n"
     "  - config_name: bunk-bed-clearance\n    data_files: data/bunk-bed-clearance.csv\n"
     "  - config_name: outdoor-cover-size\n    data_files: data/outdoor-cover-size.csv\n"),
    ("| 24 | Closet Aisle Width | 15 | `data/closet-aisle.csv` |",
     "| 24 | Closet Aisle Width | 15 | `data/closet-aisle.csv` |\n"
     "| 25 | Lighting Placement Heights | 12 | `data/lighting-placement.csv` |\n"
     "| 26 | Sectional Sofa Depth & Room Fit | 14 | `data/sectional-sofa-depth.csv` |\n"
     "| 27 | Bunk Bed Clearance & Guardrail | 14 | `data/bunk-bed-clearance.csv` |\n"
     "| 28 | Outdoor Furniture Cover Size | 16 | `data/outdoor-cover-size.csv` |"),
    ("| Closet Aisle Width | <https://reewii.com/pages/closet-aisle> |",
     "| Closet Aisle Width | <https://reewii.com/pages/closet-aisle> |\n"
     "| Lighting Placement Heights | <https://reewii.com/pages/lighting-placement> |\n"
     "| Sectional Sofa Depth & Room Fit | <https://reewii.com/pages/sectional-sofa-depth> |\n"
     "| Bunk Bed Clearance & Guardrail | <https://reewii.com/pages/bunk-bed-clearance> |\n"
     "| Outdoor Furniture Cover Size | <https://reewii.com/pages/outdoor-cover-size> |"),
    ("- Archival copy with DOI **10.5281/zenodo.25243603**: <https://doi.org/10.5281/zenodo.25243603>",
     "- Concept DOI (always newest release) **10.5281/zenodo.25243603**: "
     "<https://doi.org/10.5281/zenodo.25243603>\n"
     "- This release, v%s (28 tables, %d rows, %s), version DOI **10.5281/zenodo.25672388**: "
     "<https://doi.org/10.5281/zenodo.25672388>" % (VER, NR, DATE)),
]

missed = []
for old, new in REPS:
    if old not in s:
        missed.append(old[:60])
        continue
    s = s.replace(old, new, 1)
print("missed:", missed)
print("len %d -> %d" % (len(io.open(README, encoding="utf-8").read()), len(s)))
io.open(os.path.join(ROOT, "dist", "hf-readme-v250.md"), "w", encoding="utf-8").write(s)

if not APPLY:
    print("[dry-run]")
    sys.exit(0)

io.open(README, "w", encoding="utf-8", newline="").write(s)

from huggingface_hub import HfApi
api = HfApi(token=open(os.path.join(ROOT, ".hf_token"), encoding="utf-8").read().strip())
repo = "reewii/reewii-open-data"
for k in ("sectional-sofa-depth", "bunk-bed-clearance", "outdoor-cover-size"):
    src = os.path.join(ROOT, "data", k + ".csv")
    info = api.upload_file(path_or_fileobj=src, path_in_repo="data/%s.csv" % k,
                           repo_id=repo, repo_type="dataset",
                           commit_message="data: add %s (v2.5.0)" % k)
    print("csv", k, getattr(info, "commit_url", "ok"))
info = api.upload_file(path_or_fileobj=README, path_in_repo="README.md",
                       repo_id=repo, repo_type="dataset",
                       commit_message="card: v2.5.0, 28 tables, 331 rows, version DOI 25672388")
print("readme:", getattr(info, "commit_url", "ok"))
