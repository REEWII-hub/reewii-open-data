# -*- coding: utf-8 -*-
"""解决 rebase 冲突：取远端侧（已去 Dataverse），再把计数/版本口径重新套上。"""
import io
import os
import subprocess

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
FILES = ["dist/hf-space/README.md", "dist/hf-space/index.html", "docs/README.md", "llms.txt"]

RULES = [
    ("275 rows across 24 tables", "287 rows across 25 tables"),
    ("24 tables and 275 rows", "25 tables and 287 rows"),
    ("24 tables, 275 rows, 422 columns", "25 tables, 287 rows, 438 columns"),
    ("24 CSV tables, 275 rows, 422 columns", "25 CSV tables, 287 rows, 438 columns"),
    ("24 tables, 275 rows", "25 tables, 287 rows"),
    ("24 tables (275 rows, 422 columns)", "25 tables (287 rows, 438 columns)"),
    ("All 24 tables", "All 25 tables"),
    ("24 tables of US furniture", "25 tables of US furniture"),
    ("24 datasets", "25 datasets"),
    ("24 tables", "25 tables"),
    ("275 rows", "287 rows"),
    ("422 columns", "438 columns"),
    ("10.5281/zenodo.25290889", "10.5281/zenodo.25448057"),
]

for rel in FILES:
    p = os.path.join(REPO, rel.replace("/", os.sep))
    subprocess.check_call(["git", "-C", REPO, "checkout", "--theirs", "--", rel])
    txt = io.open(p, encoding="utf-8", errors="surrogateescape", newline="").read()
    n = 0
    for old, new in RULES:
        if old in txt:
            n += txt.count(old)
            txt = txt.replace(old, new)
    io.open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(txt)
    left = sum(txt.count(x) for x in ("24 tables", "275 rows", "422 columns", "25290889", "24 datasets"))
    print("%-28s replaced=%d residual=%d" % (rel, n, left))
    subprocess.check_call(["git", "-C", REPO, "add", rel])
print("staged")
