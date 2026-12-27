# -*- coding: utf-8 -*-
"""打印待改文件里的旧口径上下文（dry-run，不改文件）。"""
import io
import os
import re

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
FILES = [
    "docs/index.html", "docs/README.md", "llms.txt",
    "dist/kaggle/dataset-metadata.json", "dist/kaggle/README.md", "dist/kaggle/version-notes.md",
    "dist/huggingface/README.md", "dist/hf-space/README.md", "dist/hf-space/index.html",
    "mkdocs/index.md", "gitbook/README.md", "CITATION.cff", "hf/live-README.md",
    "packages/pypi/README.md", "packages/npm/README.md",
]
PAT = re.compile(r"(24\s*(?:tables|datasets|CSV tables)|275\s*rows|422\s*columns|v2\.2\.0|25290889)", re.I)

for rel in FILES:
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(p):
        print("== %s  MISSING" % rel)
        continue
    txt = io.open(p, encoding="utf-8", errors="replace").read()
    hits = list(PAT.finditer(txt))
    print("== %s  hits=%d" % (rel, len(hits)))
    seen = set()
    for m in hits:
        snip = re.sub(r"\s+", " ", txt[max(0, m.start() - 70):m.end() + 70])
        key = snip[:50]
        if key in seen:
            continue
        seen.add(key)
        print("   ...%s..." % snip)
