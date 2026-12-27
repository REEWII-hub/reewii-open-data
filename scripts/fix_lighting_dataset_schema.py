# -*- coding: utf-8 -*-
"""补齐 lighting-placement 的 Dataset 结构化数据，并把 DataCatalog 从 24 条补到 25 条。

背景：25 个数据表里，第 25 张 lighting-placement 页面没有任何 metafield，
所以 rw-dataset-schema.liquid 什么都不输出 —— 这张表对 Google Dataset Search
和读 JSON-LD 的 AI 引擎等于不存在；同时 /pages/open-data 的 DataCatalog
metafield（custom.catalog_json）里只有 24 条，机器可读口径与页面正文的 25 冲突。

用法：
  python scripts/fix_lighting_dataset_schema.py            # dry-run，打印要写什么
  python scripts/fix_lighting_dataset_schema.py --apply    # 真写
"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

APPLY = "--apply" in sys.argv

LIGHT_ID = "gid://shopify/Page/173705429286"
OPEN_DATA_ID = "gid://shopify/Page/173418971430"
PAGE_URL = "https://reewii.com/pages/lighting-placement"
CSV_URL = "https://github.com/REEWII-hub/reewii-open-data/raw/main/data/lighting-placement.csv"
JSON_URL = "https://github.com/REEWII-hub/reewii-open-data/raw/main/data/lighting-placement.json"

DATASET = {
    "@context": "https://schema.org",
    "@type": "Dataset",
    "@id": PAGE_URL + "#dataset",
    "name": "ReeWii Lighting Placement Height Dataset",
    "alternateName": "Pendant, sconce and recessed heights, row by row with the publisher",
    "description": (
        "Twelve lighting fixture placements: pendant above a kitchen island or a dining table, "
        "wall sconce beside a mirror, bed, door or along a hallway, and recessed downlights for "
        "general lighting, wall washing and art. Each row gives the reference surface and its height, "
        "the fixture bottom above that surface and above the floor, the centre-to-centre spacing, "
        "the offset from the edge, and the drop added per foot of ceiling above 8 ft. Every row names "
        "the publisher it came from (source_type published_guidance) with the source URL, so a figure "
        "can be checked against the manufacturer or guide rather than taken on trust. 12 rows, 16 columns."
    ),
    "url": PAGE_URL,
    "version": "1.0.0",
    "license": "https://creativecommons.org/licenses/by/4.0/",
    "isAccessibleForFree": True,
    "creator": {"@type": "Organization", "name": "ReeWii", "url": "https://reewii.com"},
    "publisher": {"@type": "Organization", "name": "ReeWii", "url": "https://reewii.com"},
    "includedInDataCatalog": {
        "@type": "DataCatalog",
        "name": "ReeWii Open Data",
        "url": "https://github.com/REEWII-hub/reewii-open-data",
    },
    "isPartOf": {
        "@type": "DataCatalog",
        "@id": "https://reewii.com/pages/open-data#catalog",
        "name": "ReeWii Open Data",
        "url": "https://reewii.com/pages/open-data",
    },
    "datePublished": "2026-12-20",
    "dateModified": "2026-12-20",
    "author": {"@type": "Person", "name": "ReeWii Home Team",
               "url": "https://reewii.com/pages/about"},
    "spatialCoverage": {"@type": "Place", "name": "United States"},
    "temporalCoverage": "2026/..",
    "keywords": [
        "pendant light height above island",
        "how high to hang pendant lights over a kitchen island",
        "wall sconce height",
        "recessed lighting spacing",
        "how far apart should recessed lights be",
        "bathroom sconce height above vanity",
    ],
    "measurementTechnique": (
        "Each row reproduces one published installation figure, in inches, and records the publisher "
        "and URL it came from; source_type marks it as published guidance rather than a ReeWii "
        "measurement. Heights above the reference surface are measured to the bottom of the fixture; "
        "sconce heights are to the centre of the fixture. The recessed-art row is a computed setback, "
        "0.5774 x the drop from ceiling to art centre (30 degree aim from vertical)."
    ),
    "variableMeasured": [
        {"@type": "PropertyValue", "name": "context", "description": "The installation case, e.g. kitchen island pendant or hallway sconce run."},
        {"@type": "PropertyValue", "name": "fixture", "description": "Fixture family: pendant, sconce or downlight."},
        {"@type": "PropertyValue", "name": "reference_surface", "description": "What the height is measured from: countertop, tabletop, floor or ceiling."},
        {"@type": "PropertyValue", "name": "surface_height_in", "unitText": "in", "description": "Height of the reference surface above the finished floor."},
        {"@type": "PropertyValue", "name": "bottom_above_surface_min_in", "unitText": "in", "description": "Low end of the published band for the fixture bottom above the reference surface."},
        {"@type": "PropertyValue", "name": "bottom_above_surface_max_in", "unitText": "in", "description": "High end of that band."},
        {"@type": "PropertyValue", "name": "bottom_above_floor_min_in", "unitText": "in", "description": "Low end of the published band measured from the finished floor."},
        {"@type": "PropertyValue", "name": "bottom_above_floor_max_in", "unitText": "in", "description": "High end of the floor band."},
        {"@type": "PropertyValue", "name": "spacing_center_in", "unitText": "in", "description": "Centre-to-centre spacing where the source gives one, e.g. half the ceiling height for general downlights."},
        {"@type": "PropertyValue", "name": "offset_in", "unitText": "in", "description": "Distance in from an edge, end or wall as stated by the source."},
        {"@type": "PropertyValue", "name": "ceiling_step_in_per_ft", "unitText": "in/ft", "description": "Extra drop added to the fixture height per foot of ceiling above 8 ft."},
        {"@type": "PropertyValue", "name": "source_type", "description": "published_guidance for every row: the figure comes from a manufacturer or home-improvement guide, not a ReeWii measurement."},
    ],
    "distribution": [
        {"@type": "DataDownload", "name": "lighting-placement.csv", "contentUrl": CSV_URL,
         "encodingFormat": "text/csv", "contentSize": "3490 B"},
        {"@type": "DataDownload", "name": "lighting-placement.json", "contentUrl": JSON_URL,
         "encodingFormat": "application/json"},
        {"@type": "DataDownload", "name": "Kaggle mirror: ReeWii Lighting Placement Height Dataset",
         "contentUrl": "https://www.kaggle.com/datasets/reewiishop/reewii-open-data",
         "encodingFormat": "text/csv"},
        {"@type": "DataDownload", "name": "Hugging Face mirror: ReeWii Lighting Placement Height Dataset",
         "contentUrl": "https://huggingface.co/datasets/reewii/reewii-open-data",
         "encodingFormat": "text/csv"},
    ],
    "citation": ("ReeWii. \"ReeWii Lighting Placement Height Dataset,\" v1.0.0 (2026-12-20). "
                 "https://reewii.com/pages/lighting-placement"),
    "identifier": "https://doi.org/10.5281/zenodo.25243603",
    "sameAs": [
        "https://doi.org/10.5281/zenodo.25243603",
        "https://www.kaggle.com/datasets/reewiishop/reewii-open-data",
        "https://huggingface.co/datasets/reewii/reewii-open-data",
        "https://github.com/REEWII-hub/reewii-open-data",
        "https://doi.org/10.6084/m9.figshare.35336998",
    ],
    "associatedMedia": [],
}

CATALOG_ENTRY = {
    "@type": "Dataset",
    "@id": PAGE_URL + "#dataset",
    "name": "Lighting placement height dataset",
    "description": (
        "Twelve lighting placements — pendant above an island or dining table, sconce beside a mirror, "
        "bed or door, recessed downlights for general light, wall wash and art — each with the fixture "
        "height above its reference surface and above the floor, spacing, offset and the ceiling step "
        "per foot above 8 ft, plus the publisher and URL for the figure. 12 rows, 16 columns."
    ),
    "url": PAGE_URL,
    "version": "1.0.0",
    "dateModified": "2026-12-20",
    "license": "https://creativecommons.org/licenses/by/4.0/",
    "isAccessibleForFree": True,
    "creator": {"@type": "Organization", "name": "ReeWii", "url": "https://reewii.com"},
    "distribution": [
        {"@type": "DataDownload", "name": "lighting-placement.csv", "contentUrl": CSV_URL,
         "encodingFormat": "text/csv"},
        {"@type": "DataDownload", "name": "lighting-placement.json", "contentUrl": JSON_URL,
         "encodingFormat": "application/json"},
    ],
}

cat_path = os.path.join(ROOT, "theme_snapshot", "open-data__catalog_json.json")
cat = json.load(io.open(cat_path, encoding="utf-8"))
before = len(cat["dataset"])
handles = [e["url"].rsplit("/", 1)[-1] for e in cat["dataset"]]
print("catalog before:", before, "entries")
print("has lighting-placement:", "lighting-placement" in handles)
print("catalog root keys:", list(cat))
print("catalog description:", cat.get("description", "")[:200])

if "lighting-placement" not in handles:
    cat["dataset"].append(CATALOG_ENTRY)
cat["dateModified"] = "2026-12-25"
print("catalog after:", len(cat["dataset"]), "entries; dateModified =", cat["dateModified"])

MF = """
mutation($mf: [MetafieldsSetInput!]!) {
  metafieldsSet(metafields: $mf) {
    metafields { id namespace key type }
    userErrors { field message code }
  }
}
"""

ops = [
    {
        "ownerId": LIGHT_ID,
        "namespace": "custom",
        "key": "dataset_json",
        "type": "json",
        "value": json.dumps(DATASET, ensure_ascii=False, separators=(",", ":")),
    },
    {
        "ownerId": OPEN_DATA_ID,
        "namespace": "custom",
        "key": "catalog_json",
        "type": "json",
        "value": json.dumps(cat, ensure_ascii=False, separators=(",", ":")),
    },
]

for op in ops:
    print("\n%s / %s  -> %d chars" % (op["ownerId"], op["key"], len(op["value"])))

if not APPLY:
    print("\n[dry-run] 没写入。加 --apply 执行。")
    sys.exit(0)

for op in ops:
    r = gql(MF, {"mf": [op]})
    print(json.dumps(r, ensure_ascii=False))
