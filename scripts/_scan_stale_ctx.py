# -*- coding: utf-8 -*-
"""列出仓库内所有旧口径（24 tables / 275 rows / 422 columns / v2.2.0 / doi 25290889）的上下文，供逐条判定。"""
import io
import os
import re

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
SKIP_DIRS = {".git", "node_modules", "data", "dist\\mirrors"}
EXTS = (".html", ".md", ".txt", ".json", ".cff", ".csv")
PAT = re.compile(r"24 tables|275 rows|422 columns|v2\.2\.0|25290889")

rows = []
for root, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in (".git", "node_modules")]
    rel_root = os.path.relpath(root, REPO)
    if any(rel_root.startswith(s) for s in SKIP_DIRS if s != ".git"):
        continue
    for fn in files:
        if not fn.endswith(EXTS):
            continue
        p = os.path.join(root, fn)
        try:
            txt = io.open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if not PAT.search(txt):
            continue
        rel = os.path.relpath(p, REPO)
        for m in PAT.finditer(txt):
            s = max(0, m.start() - 90)
            frag = txt[s:m.end() + 60].replace("\n", " ")
            rows.append((rel, m.group(0), re.sub(r"\s+", " ", frag)))

print("total hits:", len(rows))
cur = None
for rel, hit, frag in rows:
    if rel != cur:
        print("\n### " + rel)
        cur = rel
    print("  [%s] ...%s..." % (hit, frag))
