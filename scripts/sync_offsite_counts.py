# -*- coding: utf-8 -*-
"""把外站副本里的旧口径统一到 25 表 / 287 行 / 438 列 / v2.4.0（版本 DOI 25448057）。

只改「当前口径」表述，不动 changelog 里的历史行。
用法: python scripts/sync_offsite_counts.py [--apply]
"""
import io
import os
import re
import sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
APPLY = "--apply" in sys.argv

COMMON = [
    # 计数：先长后短，避免二次替换
    ("275 rows across 24 tables", "287 rows across 25 tables"),
    ("24 tables and 275 rows", "25 tables and 287 rows"),
    ("24 tables, 275 rows, 422 columns", "25 tables, 287 rows, 438 columns"),
    ("24 CSV tables, 275 rows, 422 columns", "25 CSV tables, 287 rows, 438 columns"),
    ("24 tables, 275 rows", "25 tables, 287 rows"),
    ("24 tables (275 rows, 422 columns)", "25 tables (287 rows, 438 columns)"),
    ("24 tables, 275 rows, inches", "25 tables, 287 rows, inches"),
    ("**24 tables, 275 rows, inches, no dependencies.**", "**25 tables, 287 rows, inches, no dependencies.**"),
    ("| 24 tables in total", "| 25 tables in total"),
    ("All 24 tables", "All 25 tables"),
    ("24 tables of US furniture", "25 tables of US furniture"),
    ("24 datasets, 275 rows", "25 datasets, 287 rows"),
    ("24 datasets", "25 datasets"),
    ("24 tables", "25 tables"),
    ("275 rows", "287 rows"),
    ("422 columns", "438 columns"),
    # 版本 DOI 指向当前版
    ("10.5281/zenodo.25290889", "10.5281/zenodo.25448057"),
]

PER_FILE = {
    "docs/index.html": [("Release 2.2.0, 275 rows, CC BY 4.0.", "Release 2.4.0, 287 rows, CC BY 4.0.")],
    "dist/kaggle/version-notes.md": [],  # changelog，保留历史
    "CITATION.cff": [
        ('Version DOI for data release v2.2.0 (24 tables, 275 rows).',
         'Version DOI for data release v2.4.0 (25 tables, 287 rows).'),
    ],
    "packages/pypi/README.md": [
        ("v2.2.0. DOI 10.5281/zenodo.25290889", "v2.4.0. DOI 10.5281/zenodo.25448057"),
    ],
    "packages/npm/README.md": [
        ("v2.2.0. DOI 10.5281/zenodo.25290889", "v2.4.0. DOI 10.5281/zenodo.25448057"),
    ],
    "llms.txt": [("Zenodo latest version DOI: 10.5281/zenodo.25290889", "Zenodo latest version DOI: 10.5281/zenodo.25448057")],
}

FILES = [
    "docs/index.html", "docs/README.md", "llms.txt",
    "dist/kaggle/dataset-metadata.json", "dist/kaggle/README.md", "dist/kaggle/version-notes.md",
    "dist/huggingface/README.md", "dist/hf-space/README.md", "dist/hf-space/index.html",
    "mkdocs/index.md", "gitbook/README.md", "CITATION.cff", "hf/live-README.md",
    "packages/pypi/README.md", "packages/npm/README.md",
]

PAT = re.compile(r"24\s*(?:tables|datasets|CSV tables)|275\s*rows|422\s*columns|v2\.2\.0|25290889")

total = 0
for rel in FILES:
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(p):
        print("MISSING %s" % rel)
        continue
    txt = io.open(p, encoding="utf-8", errors="surrogateescape").read()
    orig = txt
    pairs = PER_FILE.get(rel, [])
    if rel == "dist/kaggle/version-notes.md":
        print("%-34s SKIP (changelog)" % rel)
        continue
    for old, new in pairs + COMMON:
        if old in txt:
            n = txt.count(old)
            txt = txt.replace(old, new)
            print("   %-34s x%-3d %s" % (rel, n, old[:56]))
            total += n
    if txt != orig:
        if APPLY:
            io.open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(txt)
        left = len(PAT.findall(txt))
        print("%-34s %s  residual=%d" % (rel, "WROTE" if APPLY else "DRY", left))
    else:
        print("%-34s no change" % rel)

print("\ntotal replacements=%d  apply=%s" % (total, APPLY))
