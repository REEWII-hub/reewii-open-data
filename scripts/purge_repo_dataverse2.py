# -*- coding: utf-8 -*-
"""精确清理仓库里的哈佛 Dataverse 引用（保留结构，不产生坏链）。
用法：python purge_repo_dataverse2.py [plan|apply]"""
import io, json, os, re, sys

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
MODE = (sys.argv[1] if len(sys.argv) > 1 else "plan").lower()
SKIP = {".git", "node_modules", ".wrangler", "_upload_stage", "data"}
ZEN_VER = "10.5281/zenodo.25448057"

DV_URL = "https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5"
DV_DOI_URL = "https://doi.org/10.7910/DVN/QESCI5"
NOTE_MD = "Harvard Dataverse copy withdrawn in December 2026 (content type not supported there) — not citable"

RULES = [
    # JSON-LD: identifier 指向仍在的 Zenodo 版本 DOI
    ('"identifier":"10.7910/DVN/QESCI5"', '"identifier":"%s"' % ZEN_VER),
    # sameAs 数组里去掉两条坏链
    ('"https://doi.org/10.7910/DVN/QESCI5",', ''),
    ('"%s",' % DV_URL, ''),
    # markdown 列表行
    ("- Harvard Dataverse: 10.7910/DVN/QESCI5",
     "- Harvard Dataverse: copy withdrawn in December 2026 (content type not supported there) — not citable"),
    ("- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse: <%s>" % DV_URL,
     "- (%s)" % NOTE_MD),
    # HTML 锚点
    ('<a href="%s" target="_blank" rel="noopener">Harvard Dataverse</a>,' % DV_DOI_URL, ''),
    ('<a href="%s">Harvard Dataverse</a>,' % DV_DOI_URL, ''),
    ('<a href="%s">Harvard Dataverse</a>' % DV_DOI_URL, 'Harvard Dataverse (withdrawn)'),
    ('<a href="%s" target="_blank" rel="noopener">Harvard Dataverse</a>' % DV_DOI_URL,
     'Harvard Dataverse (withdrawn)'),
    # 表格单元格
    ("| Harvard Dataverse | `10.7910/DVN/QESCI5` |",
     "| Harvard Dataverse | withdrawn |"),
]

changed = {}
for root, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for f in files:
        if not f.endswith((".md", ".txt", ".html", ".json", ".cff")):
            continue
        p = os.path.join(root, f)
        try:
            txt = io.open(p, encoding="utf-8").read()
        except Exception:
            continue
        if "dataverse" not in txt.lower():
            continue
        new = txt
        for a, b in RULES:
            new = new.replace(a, b)
        # 兜底：仍带 dataverse 链接的行，整行删掉（只删纯链接行/列表行）
        keep = []
        for line in new.splitlines():
            low = line.lower()
            if "dataverse" in low and ("withdrawn" not in low) and (
                    "http" in low and (line.strip().startswith("-") or line.strip().startswith("<")
                                       or line.strip().startswith("["))):
                continue
            keep.append(line)
        new = "\n".join(keep)
        if new != txt:
            changed[p] = (txt, new)

print("files:", len(changed))
for p, (a, b) in sorted(changed.items()):
    rel = os.path.relpath(p, REPO)
    print("\n--- %s (%d -> %d)" % (rel, len(a), len(b)))
    if MODE == "plan":
        import difflib
        for l in list(difflib.unified_diff(a.splitlines(), b.splitlines(), lineterm="", n=0))[2:12]:
            print("   ", l[:220])

if MODE == "apply":
    for p, (a, b) in changed.items():
        io.open(p, "w", encoding="utf-8", newline="").write(b)
    print("\nwritten", len(changed))
