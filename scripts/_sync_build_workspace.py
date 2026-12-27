# -*- coding: utf-8 -*-
"""把 _tmp_gh_repo（= origin/main 口径）里的活体文档覆盖到构建工作区，再重建镜像。

只覆盖版本口径相关文件，不动 data/ 与脚本。
"""
import os
import shutil

SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
DST = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"

PATHS = [
    "docs/index.html",
    "docs/README.md",
    "docs/llms.txt",
    "llms.txt",
    "CITATION.cff",
    "hf/live-README.md",
    "dist/huggingface/README.md",
    "dist/kaggle/README.md",
    "dist/kaggle/dataset-metadata.json",
    "dist/hf-space/index.html",
    "dist/hf-space/README.md",
    "packages/pypi/README.md",
    "packages/npm/README.md",
    "gitbook/README.md",
    "mkdocs/index.md",
]
for d in ("gitbook", "mkdocs"):
    for fn in sorted(os.listdir(os.path.join(SRC, d))):
        if fn.endswith(".md"):
            PATHS.append(d + "/" + fn)

done = 0
for rel in PATHS:
    s = os.path.join(SRC, rel.replace("/", os.sep))
    d = os.path.join(DST, rel.replace("/", os.sep))
    if not os.path.exists(s):
        print("SRC MISSING", rel)
        continue
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(s, d)
    done += 1
print("copied:", done)
