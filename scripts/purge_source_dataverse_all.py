# -*- coding: utf-8 -*-
"""内容源去 Dataverse（docs/llms.txt、docs/README.md、hf README、render-site、根 llms.txt、build_hf_space 模板）。

字节级读写，保留原换行符。
"""
import io, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

LLMS_OLD = "- Harvard Dataverse: 10.7910/DVN/QESCI5"
LLMS_NEW = "- Harvard Dataverse: copy withdrawn December 2026 (content type not supported there) - not citable"
README_OLD = "- Harvard Dataverse (DOI): https://doi.org/10.7910/DVN/QESCI5"
README_NEW = "- Harvard Dataverse (DOI): withdrawn December 2026, not citable - use the Zenodo DOI above"
HF_OLD = ("- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse: "
          "<https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/QESCI5>")
HF_NEW = ("- Archival copy with DOI **10.7910/DVN/QESCI5** in Harvard Dataverse - "
          "**withdrawn in December 2026** at the repository's request; do not cite that DOI.")
IDX_LINK_OLD = ('  Same data on <a href="https://doi.org/10.7910/DVN/QESCI5" target="_blank" rel="noopener">Harvard Dataverse</a>,')
IDX_LINK_NEW = '  Same data in Zenodo (the Harvard Dataverse copy was withdrawn in December 2026),'

JOBS = [
    ("docs/llms.txt", [(LLMS_OLD, LLMS_NEW)]),
    ("render-site/llms.txt", [(LLMS_OLD, LLMS_NEW)]),
    ("llms.txt", [(LLMS_OLD, LLMS_NEW)]),
    ("docs/README.md", [(README_OLD, README_NEW)]),
    ("hf/reewii-open-data/README.md", [(HF_OLD, HF_NEW)]),
    ("render-site/index.html", [
        ('"identifier":"10.7910/DVN/QESCI5"', '"identifier":"10.5281/zenodo.25448057"'),
        ('"sameAs":["https://doi.org/10.7910/DVN/QESCI5"', '"sameAs":["https://doi.org/10.5281/zenodo.25243603"'),
        (IDX_LINK_OLD, IDX_LINK_NEW),
        ('"description":"24 tables of US furniture dimensions', '"description":"25 tables of US furniture dimensions'),
    ]),
    ("scripts/build_hf_space.py", [
        (IDX_LINK_OLD, IDX_LINK_NEW),
        ('"identifier": "10.7910/DVN/QESCI5",', '"identifier": "10.5281/zenodo.25448057",'),
        ('        "https://doi.org/10.7910/DVN/QESCI5",', '        "https://doi.org/10.5281/zenodo.25243603",'),
        (README_OLD, README_NEW),
        ('"description": "24 tables of US furniture dimensions', '"description": "25 tables of US furniture dimensions'),
    ]),
]

for rel, pairs in JOBS:
    p = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(p):
        print("MISS %s" % rel)
        continue
    raw = io.open(p, "rb").read()
    txt = raw.decode("utf-8")
    hit = 0
    for old, new in pairs:
        c = txt.count(old)
        hit += c
        txt = txt.replace(old, new)
    if hit:
        io.open(p, "wb").write(txt.encode("utf-8"))
    left = txt.lower().count("10.7910")
    print("%-34s replaced=%d remaining=%d" % (rel, hit, left))
