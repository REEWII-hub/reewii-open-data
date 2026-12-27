# -*- coding: utf-8 -*-
"""追加台账 §36.118：数据页版本口径统一 + changelog 标题纠错 + 旧计数清理。"""
import io
import os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.118 版本口径全站统一：25 个数据页去「Catalogue v2.3.0」+ 三页旧计数纠错（2026-12-22）

### 36.118.1 发现的矛盾
25 个数据表页的元信息条写的是 `Catalogue v2.3.0 · data v2.4.0`，正文两处写「Catalogue release v2.3.0 — data v2.4.0」、引用行写 `(catalogue release v2.3.0; table first published …)`、BibTeX 的 `note` 也带 `catalogue release v2.3.0`、Scope 段写 `inside catalogue release v2.3.0 (data v2.4.0)`。

这套「目录版本 / 数据版本」双轨表述在 v2.3.0 时是有意的（当时 2.3.0 只改文档、数据仍是 2.4.0），但对 AI 引擎是纯噪声：同一页出现两个版本号，最容易被摘成「这个数据集是 v2.3.0 的」。

### 36.118.2 统一方案与执行
`scripts/align_data_page_versions.py`（plan / apply 两段式），5 条精确替换 + 1 条日期通配正则：

| 原 | 新 |
| --- | --- |
| `<span>Catalogue <b>v2.3.0</b> · data <b>v2.4.0</b></span>` | `<span><b>v2.4.0</b> · 25 datasets</span>` |
| `<b>Catalogue release v2.3.0 — data v2.4.0, 25 datasets, 287 rows, CC BY 4.0.</b>` | `<b>Release v2.4.0, 25 datasets, 287 rows, CC BY 4.0.</b>` |
| `(catalogue release v2.3.0; table first published YYYY-MM-DD)` | `(table first published YYYY-MM-DD)` |
| `note = {v2.4.0 [Data set], catalogue release v2.3.0, CC BY 4.0},` | `note = {v2.4.0 [Data set], CC BY 4.0},` |
| `table v1.0.0, inside catalogue release v2.3.0 (data v2.4.0)` | `table v1.0.0, inside release v2.4.0` |

执行结果：**24 页写入，`userErrors` 全 `[]`**（每页 4–5 处替换），`lighting-placement` 本来没有旧串（新建页）。plan 阶段 24/24 页替换后 `v2.3.0` 残留均为 0，写入后线上复核：
- `mattress-sizes` / `sofa-sizes` 等抽样 `v2.3.0 = 0`，元信息条渲染为 `v2.4.0 · 25 datasets`；
- `furniture-clearance-dimensions`、`mattress-sizes` 的旧口径扫描（24 tables / 275 rows / 24 datasets / v2.3.0）**全 clean**。

### 36.118.3 同时修掉的三页旧计数
| 位置 | 原文 | 改为 |
| --- | --- | --- |
| `/pages/cite-reewii-open-data` 正文 | 「publishes **24** furniture dimension and clearance datasets, **287 rows**」（自相矛盾：287 行 = 25 表） | 25 datasets |
| `/pages/open-data` 镜像说明 ×2 | Strikingly / Google Sites「same **24** table links」 | 25 table links |
| `/pages/open-data-changelog` 正文 | 「do not cite it for the **24-table** set」 | 25-table set |
| `/pages/open-data-changelog` `global.title_tag` | 「8 releases, **24 datasets, 275 rows**」 | 「25 datasets, 287 rows, every release」 |
| `/pages/open-data-changelog` `global.description_tag` | 「4 to **24** tables, 54 to **275** rows」 | 「4 to 25 tables, 54 to 287 rows」 |

写入方式：页面 body 走 `pageUpdate`（三页 `userErrors: []`）；标题与描述走 `metafieldsSet`（`global.title_tag` / `global.description_tag`，`userErrors: []`）。
线上复核：changelog `<title>` = `ReeWii Open Data changelog: 25 datasets, 287 rows, every release`；desc 同步。
注：`Page` 类型在 API `2026-10` 里**没有 `seo` 字段**（`pageByHandle` 也不存在），页面的 SEO 标题/描述只能用 `global.title_tag` / `global.description_tag` 元字段改——这条记下来，别再试 `page` 上的 `seo`。

### 36.118.4 保留的历史表述（不是错误）
- `/pages/open-data`：「The v2.2.0 DOI … covers the **24-table** set and is superseded」——v2.2.0 确实是 24 表。
- changelog：「Existing **24 tables** unchanged」「previous deposit 2.2.0 held **24 datasets and 275 rows**」——历史事实。
- `/pages/cite-reewii-open-data` 版本表的 v2.3.0 行（documentation only）——历史事实。

### 36.118.5 IndexNow 与 sitemap
- 主站 `reewii.com` **无法用 IndexNow**：key 文件必须在域根，而 Shopify 不允许在 `/` 放静态 txt（实测 `https://reewii.com/<key>.txt` → 404）。改走 sitemap：`sitemap_pages_1.xml` 里被改页面的 `lastmod` 为 `2026-12-21T10:57–11:03-08:00`，Shopify 已自动更新。
- 7 个自控镜像可在各自域根放 key，本轮已逐站提交 200（见 §36.117.2）。

### 36.118.6 仓库清理
rebase 期间暂存的 `dist/_stash_lighting-placement.csv.bak` 与 `data/lighting-placement.csv` 结构一致（12 行 × 16 列，差异仅换行符），已删暂存副本。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(TEXT)
print("appended §36.118 | size:", os.path.getsize(LEDGER))
