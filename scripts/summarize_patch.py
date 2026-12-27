# -*- coding: utf-8 -*-
"""Build a change log CSV for the dataset-page patch and append ledger section 36.63."""
import io, os, re, csv, json

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
OUT = os.path.join(BASE, "dist", "dataset_patch")
CSVP = os.path.join(BASE, "reewii-dataset-version-cite-patch-2026-12-20.csv")
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

rows = []
for f in sorted(os.listdir(OUT)):
    if not f.endswith(".after.html"):
        continue
    h = f[:-len(".after.html")]
    before = io.open(os.path.join(OUT, h + ".before.html"), encoding="utf-8").read()
    after = io.open(os.path.join(OUT, h + ".after.html"), encoding="utf-8").read()
    rows.append({
        "handle": h,
        "url": "https://reewii.com/pages/" + h,
        "chars_before": len(before),
        "chars_after": len(after),
        "meta_chip": "Catalogue v2.3.0 · data v2.2.0" if "Catalogue <b>v2.3.0</b>" in after else "n/a (Q&A page)",
        "cite_as_para": "rw-d-release" in after,
        "concept_doi": "10.5281/zenodo.25243603" in after,
        "v100_mentions_after": len(re.findall(r"v1\.0\.0", after)),
    })

with io.open(CSVP, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(rows)
print("csv rows:", len(rows), "->", CSVP)

MARK = "<!-- §36.63 -->"
BLOCK = MARK + r"""
## §36.63 24 张数据页 + 3 张问答页统一「目录版本 + Cite as」（已上线）

**真实根因（比 open-data 页那层更深）**：E43 给 ChatGPT 写 `Version 1.0.0` 的源头不是 open-data 卡片，而是**每张数据页自己的三处标记**——meta 条 `<span>Version <b>1.0.0</b></span>`、纯文本引用 `"…," v1.0.0 (2026-12-15)`、BibTeX `note = {Version 1.0.0, CC BY 4.0}`，再加上正文 `Scope and limits` 里的 "…, v1.0.0." 和 FAQ 里两处 "cited v1.0.0"。模型抓到哪一处都会把表级首版号当成数据集版本。

**改动（27 页，pageUpdate，userErrors 全空）**：
1. meta 条：`Version 1.0.0` → `Catalogue v2.3.0 · data v2.2.0`（24 张表页）；
2. 纯文本引用：`v1.0.0 (日期).` → `v2.2.0 [Data set] (catalogue release v2.3.0; table first published 日期).`；
3. BibTeX：`note = {Version 1.0.0, CC BY 4.0}` → `note = {v2.2.0 [Data set], catalogue release v2.3.0, CC BY 4.0}`；
4. 正文口径：Scope 行改为 "table v1.0.0, inside catalogue release v2.3.0 (data v2.2.0)"；FAQ 更正句改为 "cites any release, v1.0.0 onward"；单位列注脚去掉版本号；
5. 新增 `.rw-d-release` 段（24 表页 + 3 问答页）：一句话给出 `Catalogue release v2.3.0 — data v2.2.0, 24 datasets, 275 rows, CC BY 4.0`，紧跟完整 APA（concept DOI 25243603），加 `all citation formats` / `all 24 datasets` 两条内链，位置在 meta 条正下方（首屏内）；
6. 3 张问答页（sofa-through-door / rug-size-for-living-room / king-bed-in-10x10-room）：一句话引用与 BibTeX 的 `Data:` 行补 `v2.2.0 (catalogue release v2.3.0)`，并同样插入 `.rw-d-release` 段。

**没有做的事**：没有把 v1.0.0 全删。它是表的历史首发标签，正文保留 1–2 处但一律紧邻 catalogue release 语境，避免制造"版本被抹掉"的新矛盾。

**核验**：线上 `furniture-clearance-dimensions` / `sofa-sizes` / `sofa-through-door` 均 HTTP 200，`Catalogue release v2.3.0` 各 1 次、`Cite as` 各 1 次、`rw-d-release` 3 次（类名 + 2 条 CSS）；净空页目检版本条渲染在 meta 与 KPI 卡之间，左边框强调色正常，无破版。

**产物**：`scripts\patch_dataset_pages.py`（--dry / --apply，逐页幂等）、`scripts\audit_dataset_pages.py`、`scripts\list_pages.py`、改前改后全文在 `dist\dataset_patch\<handle>.{before,after}.html`、变更清单 `reewii-dataset-version-cite-patch-2026-12-20.csv`。
"""

s = io.open(LEDGER, encoding="utf-8").read()
if MARK in s:
    print("ledger: SKIP")
else:
    if not s.endswith("\n"):
        s += "\n"
    io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(s + "\n" + BLOCK)
    print("ledger: OK")
