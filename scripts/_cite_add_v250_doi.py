import io
p = "CITATION.cff"
s = io.open(p, encoding="utf-8").read()
block = ('  - type: doi\n    value: 10.5281/zenodo.25672388\n'
         '    description: "Version DOI for data release v2.5.0 (28 tables, 331 rows)."\n')
if "25672388" not in s:
    s = s.replace("  - type: url\n", block + "  - type: url\n", 1)
    io.open(p, "w", encoding="utf-8", newline="").write(s)
print("has version DOI:", "25672388" in s)
