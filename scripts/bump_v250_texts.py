# -*- utf-8 -*-
"""Swap v2.4.0 / old version DOI for v2.5.0 across the repo's docs (text files only)."""
import io, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OLD_V, NEW_V = "2.4.0", "2.5.0"
OLD_DOI, NEW_DOI = "10.5281/zenodo.25448057", "10.5281/zenodo.25672388"
SKIP_DIR = {".git", ".venv", ".venv-pub", "__pycache__", "node_modules", "dist"}
EXT = {".md", ".txt", ".cff", ".json", ".html", ".yml", ".yaml", ".mjs"}
COUNT_LBL = [("25 tables", "28 tables"), ("287 rows", "331 rows"), ("25 datasets", "28 datasets"),
             ("25 interoperable", "28 interoperable"), ("Twenty-five", "Twenty-eight")]

changed, total = [], 0
for dp, dn, fn in os.walk(ROOT):
    dn[:] = [d for d in dn if d not in SKIP_DIR]
    for f in fn:
        if os.path.splitext(f)[1].lower() not in EXT:
            continue
        p = os.path.join(dp, f)
        try:
            s = io.open(p, encoding="utf-8").read()
        except Exception:
            continue
        o = s
        if OLD_DOI in s:
            s = s.replace(OLD_DOI, NEW_DOI)
        if OLD_V in s:
            s = s.replace("v" + OLD_V, "v" + NEW_V).replace("data " + OLD_V, "data " + NEW_V)
            s = s.replace("version: " + OLD_V, "version: " + NEW_V)
        for a, b in COUNT_LBL:
            s = s.replace(a, b)
        if s != o:
            io.open(p, "w", encoding="utf-8", newline="").write(s)
            changed.append(os.path.relpath(p, ROOT)); total += 1
print("files changed", total)
for c in changed[:25]:
    print("  ", c)
