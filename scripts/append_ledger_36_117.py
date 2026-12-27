# -*- coding: utf-8 -*-
"""追加台账 §36.117：Neocities 邮箱确认、IndexNow 重提交、cite 页版本 DOI 纠错。"""
import io
import os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.117 Neocities 邮箱确认 + 七站 IndexNow 重提交 + cite 页版本 DOI 纠错（2026-12-22）

### 36.117.1 Neocities 邮箱确认（遗留项清账）
- 邮件：Neocities Team → `sale@reewii.com`，确认码 `9f2762`，站点 `reewii-open-data`。
- 动作：GET `https://neocities.org/site/reewii-open-data/confirm_email/9f2762`（走代理）。
- 返回页正文：`Email Confirmed — Your email address has been confirmed. Thank you!`
- 站内可索引性复核：`https://reewii-open-data.neocities.org/` 无 `meta robots`，`canonical` 自指，即正常可索引。
- `https://neocities.org/api/info?site=...` 未带凭据 → 403，不影响结论（以页面与 canonical 为准）。

### 36.117.2 IndexNow 按域重提交（7 站 × 3 URL）
第一次把 7 个不同 host 塞进一个 `host: reewii.com` 的请求体 → `422 Unprocessable Entity`（IndexNow 要求 key 与 URL 同 host）。改为逐 host 提交，keyLocation 指向各自根目录的 key 文件：

| host | key 文件 | 提交 |
| --- | --- | --- |
| reewii-hub.github.io | /reewii-open-data/<key>.txt | 200 |
| reewii-open-data-explorer.netlify.app | /<key>.txt | 200 |
| reewii-open-data-explorer.vercel.app | /<key>.txt | 200 |
| reewii-open-data.onrender.com | /<key>.txt | 200 |
| reewii-open-data.pages.dev | /<key>.txt | 200 |
| reewii-open-data.neocities.org | /<key>.txt | 200 |
| reewii-reewii-open-data-explorer.static.hf.space | /<key>.txt | 200 |

每站提交 `/`、`/llms.txt`、`/sitemap.xml`，共 21 条 URL。脚本：`scripts/indexnow_per_host.py`。

### 36.117.3 主站 28 页 DOI 全扫（结论）
`scripts/scan_storefront_data_pages_doi.py`（直连、no-cache）扫 25 个数据表页 + open-data / cite / changelog：

- 25 个数据页：`10.7910 = 0`，`zenodo` 3–7 次 → 全部干净。
- `/pages/open-data`：`10.7910 = 0`，`zenodo = 15`。
- `/pages/cite-reewii-open-data`、`/pages/open-data-changelog`：各 1 处，上下文均为「Harvard Dataverse 10.7910/DVN/QESCI5 — withdrawn … do not cite it」，属刻意保留的撤回事实。

### 36.117.4 发现并修正：cite 页把 v2.4.0 的版本 DOI 写成了 v2.2.0 的
Zenodo 接口核对（`/records/<id>/export/json`）：
- `25290889` → `version: 2.2.0`，`publication_date: 2026-12-15`
- `25448057` → `version: 2.4.0`，`publication_date: 2026-12-20`

而 `/pages/cite-reewii-open-data` 有 4 处把 `25290889` 标成 v2.4.0：版本表 v2.4.0 行（且写 24 表/275 行/2026-12-15）、「Version DOI for v2.4.0」、「If your journal requires a version-specific DOI」（正文与摘要各一）。另外「Cite this page in one line」还写 24 datasets / bundle release v2.3.0 (2026-12-17)。

修正（`scripts/fix_cite_version_doi3.py`，`pageUpdate` → `userErrors: []`，19,842 → 20,009 字节）：
- 版本表新增 **v2.2.0** 行：2026-12-15 / 24 表 / 275 行 / `25290889` + concept；
- v2.4.0 行改为：2026-12-20 / 25 表 / 287 行 / `25448057` + concept；
- 两处「version-specific DOI」改指 `25448057`；
- 一行引用改「25 furniture dimension datasets」「v2.4.0 (2026-12-20)」。

线上复核（`?v=fix3` + no-cache）：`25448057` × 4、`25290889` × 1（仅 v2.2.0 行）、`10.7910` × 1（撤回说明）。PASS。

> 这类错误的代价很高：AI 引擎最爱引用「Cite this page」和版本表，写错版本 DOI 等于把引用指到旧数据上。以后每次发新版都要同步 cite 页表格 + 一行引用 + 摘要句三处。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(TEXT)
print("appended §36.117 | size:", os.path.getsize(LEDGER))
