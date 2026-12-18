import os, re, shutil
os.makedirs("gitbook", exist_ok=True)
files = sorted(f for f in os.listdir("mkdocs") if f.endswith(".md") and f != "index.md")
lines = []
for f in files:
    key = f[:-3]
    txt = open(os.path.join("mkdocs", f), encoding="utf-8").read()
    m = re.search(r"^#\s+(.+)$", txt, re.M)
    title = m.group(1).strip() if m else key
    open(os.path.join("gitbook", f), "w", encoding="utf-8", newline="").write(txt)
    lines.append("* [%s](%s.md)" % (title, key))
readme = """# ReeWii Open Data

Open reference dataset of US furniture dimensions, room clearances and fit guidance.
24 tables, 275 rows, 422 columns, licensed CC BY 4.0.

* Canonical dataset index: https://reewii.com/pages/open-data
* DOI (concept): https://doi.org/10.5281/zenodo.25243603
* DOI (version): https://doi.org/10.5281/zenodo.25290889
* Retailer site: https://reewii.com

Each page below links back to the matching dataset page on reewii.com, where the CSV files can be downloaded without registration.
"""
open("gitbook/README.md", "w", encoding="utf-8", newline="").write(readme)
open("gitbook/SUMMARY.md", "w", encoding="utf-8", newline="").write("# Table of contents\n\n* [Introduction](README.md)\n" + "\n".join(lines) + "\n")
open(".gitbook.yaml", "w", encoding="utf-8", newline="").write("root: ./gitbook/\nstructure:\n  readme: README.md\n  summary: SUMMARY.md\n")
print("pages:", len(lines))
print("\n".join(lines[:3]))
