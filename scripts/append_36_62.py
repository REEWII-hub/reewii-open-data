# -*- coding: utf-8 -*-
import io

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.62 -->"

BLOCK = MARK + r"""
## §36.62 open-data 页顶部固化「当前版本 + Cite as」（已上线）

**起因**：ChatGPT 在 E43（how do I cite furniture dimension data in a paper）里给出的 APA 条目写的是 `Version 1.0.0`——因为我们每张数据集卡片上写的是该表自己的首版号（v1.0.0、v1.2.0…），而整站目录版本（v2.3.0 / 数据 v2.2.0）只在页面下方出现。模型抓到了卡片标签，把表级版本当成了数据集版本。

**改动**：`/pages/open-data`（Page `gid://shopify/Page/173418971430`）在 meta 条与 `The catalogue` 之间插入 `rw-d-cite` 区块（52,239 → 53,455 字符），三句：
1. 当前目录版本 = v2.3.0，24 数据集 / 275 行 / CC BY 4.0；数据本身是 v2.2.0，v2.3.0 只更新文档与校验日期；并明确「卡片里的 v1.0.0 等是该表首版号，不是整站版本」。
2. Cite as 一行：`ReeWii. (2026). ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0) [Data set]. Zenodo. https://doi.org/10.5281/zenodo.25243603`，并注明版本 DOI 25290889 可用，25243604 与 figshare 35336998 是 16 表旧快照不要引。
3. 指向 cite 页与 changelog 的两条**正文内链**（不是页脚），回应 E43「没找到 cite 页」。

**顺带对齐**：`templates/agents.md.liquid`（驱动 `/llms.txt`、`/agents.md`）里「today v2.2.0, 24 tables, 275 rows」改为「today the catalogue release v2.3.0, whose data is v2.2.0 — 24 tables, 275 rows」，19,330 → 19,375 字符，避免与页面版本口径打架。

**线上核验（2026-12-20）**：
- `https://reewii.com/pages/open-data` HTTP 200，`Current catalogue release` 出现 1 次、`current-release` 1 次、`v2.3.0` 2 次；页面目检区块渲染在 meta 条下方、`The catalogue` 之上，样式沿用 `.rw-d-cite` 无错位。
- `https://reewii.com/llms.txt` HTTP 200，19,142 字符，新句已生效。
- 改前备份 `dist\open_data_before_version_block.html`，改后 `dist\open_data_after_version_block.html`；脚本 `scripts\pull_open_data_page.py`、`scripts\patch_open_data_version_block.py`、`scripts\align_llms_version.py`。
"""


def main():
    s = io.open(PATH, encoding="utf-8").read()
    if MARK in s:
        print("SKIP")
        return
    if not s.endswith("\n"):
        s += "\n"
    io.open(PATH, "w", encoding="utf-8", newline="\n").write(s + "\n" + BLOCK)
    print("OK", len(s))


main()
