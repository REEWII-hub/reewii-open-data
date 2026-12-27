# -*- coding: utf-8 -*-
"""收尾：把仓库内仍挂在活体文档上的旧口径改成真值（25 表 / 287 行 / 438 列 / v2.4.0 / 25448057）。

只动会对外渲染的文件：docs/、gitbook/、mkdocs/、dist/hf-space/。
历史归档类（_release-notes.md、dist/zenodo-doi.txt、dist/kaggle/version-notes.md、
dist/upload-package、dist/gmail_compose_urls.txt、README-UPLOAD.md）不动。
"""
import io
import os
import re

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"

FILES = ["docs/index.html", "docs/llms.txt", "dist/hf-space/index.html"]
for d in ("gitbook", "mkdocs"):
    p = os.path.join(REPO, d)
    if os.path.isdir(p):
        for fn in sorted(os.listdir(p)):
            if fn.endswith(".md"):
                FILES.append(d + "/" + fn)

PAIRS = [
    (r"24 tables", "25 tables"),
    (r"275 rows", "287 rows"),
    (r"422 columns", "438 columns"),
    (r"10\.5281/zenodo\.25290889", "10.5281/zenodo.25448057"),
    (r"zenodo\.org/records/25290889", "zenodo.org/records/25448057"),
]

total = 0
for rel in FILES:
    p = os.path.join(REPO, rel.replace("/", os.sep))
    if not os.path.exists(p):
        print("MISSING", rel)
        continue
    txt = io.open(p, encoding="utf-8", errors="surrogateescape", newline="").read()
    orig = txt
    n = 0
    for pat, rep in PAIRS:
        cnt = len(re.findall(pat, txt))
        if cnt:
            txt = re.sub(pat, rep, txt)
            n += cnt
    if txt != orig:
        io.open(p, "w", encoding="utf-8", errors="surrogateescape", newline="").write(txt)
        print("%-34s fixed=%d" % (rel, n))
        total += n
print("total replacements:", total)

# 复核：活体文件是否还有旧值
left = 0
for rel in FILES:
    p = os.path.join(REPO, rel.replace("/", os.sep))
    txt = io.open(p, encoding="utf-8", errors="surrogateescape").read()
    for pat in (r"24 tables", r"275 rows", r"422 columns", r"25290889"):
        c = len(re.findall(pat, txt))
        if c:
            left += c
            print("STILL", rel, pat, c)
print("residual:", left)
