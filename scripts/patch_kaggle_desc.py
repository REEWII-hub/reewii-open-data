# -*- coding: utf-8 -*-
"""Add the DOI / version / Cite as block to the top of the Kaggle dataset description.

Uses KaggleApi.dataset_metadata_update, which edits the description in place and does
NOT create a new dataset version (dataset_create_version would).
"""
import io, json, os, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
STAGE = os.path.join(ROOT, "dist", "kaggle_stage")
META = os.path.join(STAGE, "dataset-metadata.json")
SLUG = "reewiishop/reewii-open-data"

TOP = """**DOI — cite this: [10.5281/zenodo.25243603](https://doi.org/10.5281/zenodo.25243603)** · data v2.2.0 (catalogue release v2.3.0) · 275 rows across 24 tables · CC BY 4.0 · last verified 2026-12-16

> **Cite as:** ReeWii. (2026). *ReeWii Open Data: 24 US furniture sizing and clearance datasets* (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603
>
> That concept DOI always resolves to the newest release. Version-specific DOI for this data: 10.5281/zenodo.25290889. Do not cite 10.5281/zenodo.25243604 (16 tables, v2.0.0) — superseded snapshot. BibTeX, APA, MLA, Chicago: https://reewii.com/pages/cite-reewii-open-data

---
"""

d = json.load(io.open(META, encoding="utf-8"))
info = d["info"]
desc = info.get("description") or ""

if "10.5281/zenodo.25243603" in desc:
    print("SKIP: description already carries the DOI block")
    sys.exit(0)

info["description"] = TOP + "\n" + desc
json.dump(d, io.open(META, "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1)
print("description chars: %d -> %d" % (len(desc), len(info["description"])))

if "--apply" not in sys.argv:
    print("dry run; pass --apply to push")
    sys.exit(0)

from kaggle.api.kaggle_api_extended import KaggleApi

api = KaggleApi()
api.authenticate()
api.dataset_metadata_update(SLUG, STAGE)
print("metadata update sent")
