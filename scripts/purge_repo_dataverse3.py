# -*- coding: utf-8 -*-
"""字节级精确清理仓库里的哈佛 Dataverse 引用（保留 CRLF/BOM，diff 最小）。"""
import os

REPO = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\_tmp_gh_repo"
SKIP = {".git", "node_modules", ".wrangler", "_upload_stage", "data"}
ZEN_VER = "10.5281/zenodo.25448057"
DV_URL = "https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5"
DV_DOI_URL = "https://doi.org/10.7910/DVN/QESCI5"
NOTE = "Harvard Dataverse copy withdrawn in December 2026 (content type not supported there) — not citable"

RULES = [
    ('"identifier":"10.7910/DVN/QESCI5"', '"identifier":"%s"' % ZEN_VER),
    ('"https://doi.org/10.7910/DVN/QESCI5",', ''),
    ('"%s",' % DV_URL, ''),
    ("- Harvard Dataverse: 10.7910/DVN/QESCI5",
     "- Harvard Dataverse: copy withdrawn in December 2026 (content type not supported there) — not citable"),
    ("- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse: <%s>" % DV_URL,
     "- (%s)" % NOTE),
    ('<a href="%s" target="_blank" rel="noopener">Harvard Dataverse</a>,' % DV_DOI_URL, ''),
    ('<a href="%s">Harvard Dataverse</a>,' % DV_DOI_URL, ''),
    ('<a href="%s">Harvard Dataverse</a>' % DV_DOI_URL, 'Harvard Dataverse (withdrawn)'),
    ('<a href="%s" target="_blank" rel="noopener">Harvard Dataverse</a>' % DV_DOI_URL,
     'Harvard Dataverse (withdrawn)'),
    ("| Harvard Dataverse | `10.7910/DVN/QESCI5` |", "| Harvard Dataverse | withdrawn |"),
    ("- Harvard Dataverse (DOI): https://doi.org/10.7910/DVN/QESCI5", "- Harvard Dataverse: withdrawn in December 2026"),
]

changed = 0
for root, dirs, files in os.walk(REPO):
    dirs[:] = [d for d in dirs if d not in SKIP]
    for f in files:
        if not f.endswith((".md", ".txt", ".html", ".json", ".cff")):
            continue
        p = os.path.join(root, f)
        raw = open(p, "rb").read()
        if b"dataverse" not in raw.lower():
            continue
        new = raw
        for a, b in RULES:
            new = new.replace(a.encode("utf-8"), b.encode("utf-8"))
        # 兜底：删掉仍含 dataverse 链接的纯链接/列表行（保留换行风格）
        if b"dataverse.harvard.edu" in new.lower() or b"doi.org/10.7910" in new:
            crlf = b"\r\n" in raw
            nl = b"\r\n" if crlf else b"\n"
            out = []
            for line in new.split(nl):
                low = line.lower()
                if (b"dataverse.harvard.edu" in low or b"doi.org/10.7910" in low) and b"withdrawn" not in low:
                    st = line.strip()
                    if st.startswith(b"-") or st.startswith(b"<") or st.startswith(b"["):
                        continue
                out.append(line)
            new = nl.join(out)
        if new != raw:
            open(p, "wb").write(new)
            changed += 1
            print("  fixed %-60s %6d -> %6d" % (os.path.relpath(p, REPO), len(raw), len(new)))
print("files fixed:", changed)
