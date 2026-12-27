# -*- coding: utf-8 -*-
"""给 catalog 补 datePublished，并校验 25 条条目与真实页面 handle 一一对应。"""
import io
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from _shop_api import gql  # noqa

APPLY = "--apply" in sys.argv
OPEN_DATA_ID = "gid://shopify/Page/173418971430"
cat_path = os.path.join(ROOT, "theme_snapshot", "open-data__catalog_json.json")
cat = json.load(io.open(cat_path, encoding="utf-8"))

TABLES = """bar-stool-height bathroom-vanity-clearance bedroom-circulation bookshelf-depth-sizes
closet-aisle closet-depth-sizes coffee-table-sizes crib-clearance curtain-rod-length
desk-chair-clearance dining-chair-pullout dining-table-sizes doorway-stair-clearance
dresser-clearance furniture-clearance-dimensions kitchen-island-aisle-width laundry-clearance
lighting-placement mattress-sizes nightstand-height rug-sizes sideboard-depth sofa-sizes
tv-size-viewing-distance wall-art-hanging-height""".split()

handles = [e["url"].rsplit("/", 1)[-1] for e in cat["dataset"]]
print("entries:", len(handles), "unique:", len(set(handles)))
print("missing from catalog:", sorted(set(TABLES) - set(handles)))
print("extra in catalog:", sorted(set(handles) - set(TABLES)))
dups = {h for h in handles if handles.count(h) > 1}
print("duplicates:", dups or "none")

if "datePublished" not in cat:
    cat["datePublished"] = "2026-12-15"
    print("added datePublished =", cat["datePublished"])
if APPLY:
    v = json.dumps(cat, ensure_ascii=False, separators=(",", ":"))
    r = gql("""mutation($mf:[MetafieldsSetInput!]!){metafieldsSet(metafields:$mf){
                 metafields{id key} userErrors{field message} } }""",
            {"mf": [{"ownerId": OPEN_DATA_ID, "namespace": "custom", "key": "catalog_json",
                     "type": "json", "value": v}]})
    print(json.dumps(r, ensure_ascii=False))
    with io.open(cat_path, "w", encoding="utf-8") as f:
        f.write(v)
    print("local snapshot updated, %d chars" % len(v))
else:
    print("[dry-run]")
