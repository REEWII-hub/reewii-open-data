import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ds_path = os.path.join(BASE, "datasets.json")
data = json.load(open(ds_path, encoding="utf-8"))
if isinstance(data, dict):
    items = data.get("datasets") or data.get("items") or []
else:
    items = data

lines = []
lines.append("Reference tables for U.S. furniture fit are usually scattered across retailer spec sheets, ")
lines.append("PDF cut sheets, and forum posts that vanish without warning. This note collects the numbers ")
lines.append("I keep coming back to, and links each table so the source stays checkable.\n")

lines.append("The full set is 24 CSV tables, 275 rows, 422 columns, released under CC BY 4.0. ")
lines.append("DOI: 10.5281/zenodo.25290889 - index page: https://reewii.com/pages/open-data\n")

lines.append("## Tables\n")
for it in items:
    name = it.get("name") or it.get("title") or it.get("key")
    rows = it.get("rows")
    home = it.get("homepage") or it.get("url")
    if not home:
        continue
    rows_txt = " - {} rows".format(rows) if rows else ""
    lines.append("- {}: {}{}".format(name, home, rows_txt))

lines.append("")
lines.append("## What the columns carry\n")
lines.append("Each table ships the same four provenance columns: source_tier, source_url, checked_on, ")
lines.append("and notes. source_tier separates manufacturer spec sheets from third-party measurement ")
lines.append("posts, so a number can be traced back to the tier it came from instead of being flattened ")
lines.append("into a single unsourced figure.\n")

lines.append("## Why bother\n")
lines.append("Most fit problems are not design problems. They are a 30 inch doorway meeting a 32 inch ")
lines.append("box, or an island aisle that looked fine on a floor plan and fails once a chair pulls out. ")
lines.append("Having the clearances in one place, with the tier recorded, makes those collisions visible ")
lines.append("before delivery day.\n")

lines.append("Corrections welcome - if a number looks off against your own cut sheet, say so and I will ")
lines.append("check the source row.")

out = os.path.join(BASE, "dist", "writeas_post.md")
open(out, "w", encoding="utf-8").write("\n".join(lines))
print(out, len(items))
