import json
import os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(BASE, "datasets.json"), encoding="utf-8"))
items = data.get("datasets") if isinstance(data, dict) else data

out_dir = os.path.join(BASE, "mkdocs")
os.makedirs(out_dir, exist_ok=True)

nav = ["  - Overview: index.md"]
index_lines = [
    "# ReeWii Open Data",
    "",
    "Open reference tables for U.S. furniture dimensions and room clearances.",
    "24 CSV tables, 275 rows, 422 columns. Released under CC BY 4.0.",
    "",
    "- Dataset DOI: 10.5281/zenodo.25290889",
    "- Index page: https://reewii.com/pages/open-data",
    "",
    "## Tables",
    "",
]

for it in items:
    name = it.get("name") or it.get("key")
    rows = it.get("rows")
    cols = it.get("columns")
    home = it.get("homepage")
    handle = home.rstrip("/").split("/")[-1] if home else it.get("key")
    fname = "{}.md".format(handle)
    nav.append("  - {}: {}".format(name, fname))
    index_lines.append("- [{}]({}) - {} rows".format(name, fname, rows))
    body = [
        "# {}".format(name),
        "",
        "Full table on the ReeWii site: [{}]({})".format(home, home),
        "",
        "| field | value |",
        "| --- | --- |",
        "| rows | {} |".format(rows if rows else "-"),
        "| columns | {} |".format(cols if cols else "-"),
        "| license | CC BY 4.0 |",
        "| DOI | 10.5281/zenodo.25290889 |",
        "",
        "## What this table covers",
        "",
        "This table records {} with the same four provenance columns used across the ".format(name),
        "collection: source_tier, source_url, checked_on, notes. Keeping the tier column means a",
        "measurement can be traced back to whether it came from a manufacturer cut sheet, a",
        "third-party measurement post, or a code reference, instead of being flattened into one",
        "unsourced number.",
        "",
        "## Notes on use",
        "",
        "Dimensions are nominal unless a cell says otherwise. Clearances assume a person has room",
        "to move around the object, not just space to place it. If a value disagrees with a cut",
        "sheet you trust, the source_url column shows which row to check first.",
        "",
        "CSV download and the rest of the collection: https://reewii.com/pages/open-data",
        "",
    ]
    open(os.path.join(out_dir, fname), "w", encoding="utf-8").write("\n".join(body))

open(os.path.join(out_dir, "index.md"), "w", encoding="utf-8").write("\n".join(index_lines))

cfg = [
    "site_name: ReeWii Open Data",
    "site_url: https://reewii-open-data.readthedocs.io/",
    "site_description: Open CSV reference tables for U.S. furniture dimensions and clearances, CC BY 4.0.",
    "theme:",
    "  name: readthedocs",
    "nav:",
] + nav + [
    "",
    "markdown_extensions:",
    "  - tables",
    "",
]
open(os.path.join(BASE, "mkdocs.yml"), "w", encoding="utf-8").write("\n".join(cfg))

print("pages:", len(items) + 1)
print("dir:", out_dir)
