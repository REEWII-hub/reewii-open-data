# -*- coding: utf-8 -*-
"""追加台账 §36.119：版本一致性巡检脚本 + 每日定时任务 + cite 页第三轮修补。"""
import io
import os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

TEXT = """

## §36.119 版本一致性巡检脚本 + 每日定时任务（2026-12-22）

### 36.119.1 为什么要固化成巡检
§36.117 与 §36.118 各抓出一批「版本 / 计数漂移」：cite 页把 v2.4.0 的 DOI 写成 v2.2.0 的、25 个数据页长期挂 `Catalogue v2.3.0`、changelog 标题停在 24 datasets / 275 rows。这类错误对 GEO 的伤害是直接的——AI 引擎摘「Cite this page」和版本表，错一位就是把引用指到旧数据。人工每轮翻 28 页不现实，所以做成脚本 + 每日定时跑。

### 36.119.2 巡检脚本 `scripts/check_version_consistency.py`
**真值来源**
- 版本：Zenodo concept `10.5281/zenodo.25243603` → `/records/25243603/export/json` 的 `metadata.version`；取不到回落 `dist/zenodo-version.txt`。
- 表数 / 行数：`dist/huggingface/data/*.csv` 实际文件数 + 数据行数（当前 25 / 287）。

**检查对象**：`/pages/open-data`、`/pages/cite-reewii-open-data`、`/pages/open-data-changelog` + 25 个数据表页 = 28 页，直连（清空代理）+ `Cache-Control: no-cache`。

**五条断言**
1. 「Catalogue vX · data vY」双轨表述是否复现；
2. 捆绑版本声明（`data vX` / `release vX` / `bundle release vX` / `catalogue release vX` / `Version DOI for vX`）必须等于最新版；
3. 捆绑计数（`N datasets, M rows` / `N tables, M rows`）必须等于 25 / 287；
4. `10.7910` 必须出现在含 `withdrawn` 的句子附近；
5. 页面必须至少出现一次当前版本号（漏更新会被抓）。

**历史语境白名单**：`superseded` / `withdrawn` / `previous deposit` / `first published` / `first shipped` / `documentation only` / `do not cite` / `not citable` / `earlier` / `was v` / `onward` / `held ` / `understate` —— 落在这些词附近的历史版本号与历史计数不报错。

**第一版踩的坑（重要）**：最初把「所有 vX.Y.Z」和「所有 N rows」都当断言，结果 27/28 页全 FAIL——因为每张表自己的 `table v1.0.0` 标签和单表行数（9 rows / 12 rows）本来就是正确的。收紧成「只查捆绑级声明」后 28/28 才通过。**巡检脚本的判据必须只覆盖捆绑级事实，不要碰单表级标签。**

### 36.119.3 首跑抓到的 1 处残留
`/pages/cite-reewii-open-data` 元信息行 `Published 2026-12-20 · Dataset version 1.0.0 each · bundle release 2.3.0` 仍是 2.3.0。同页另有两处旧数：
- figshare 行「Do not cite it for all **24**」→ 25；
- GitHub 行「**Version 2.3.0** at `main`」→ 2.4.0。

`scripts/fix_cite_meta_v240.py` 写入，`userErrors: []`。复跑巡检：**28 checked / 0 failed**。

### 36.119.4 每日定时任务
- 标题：ReeWii 版本口径巡检
- 时间：每天 11:20（Asia/Shanghai），cron `20 11 * * *`；避开 7:30–10:00 / 15:30–17:00 / 19:30–20:00 高峰期
- 运行环境：本地电脑（脚本、`.env`、`dist/huggingface/data` 都在本机路径，云端拿不到）
- 行为：全 PASS 一句话回报；有 FAIL 逐页列出 handle 与具体问题；**不自动改页面**，等用户确认
- 报告落盘：`dist/version_consistency.json`
- 首次触发：2026-12-22 11:20（当天）

### 36.119.5 后续发版清单（写死在台账，避免再漏）
发新版时同一轮必须改齐这 6 处，改完跑一次巡检：
1. `/pages/cite-reewii-open-data` 版本表新增行 + 版本 DOI 句 + 一行式引用；
2. `/pages/open-data` 「which DOI to cite」段；
3. `/pages/open-data-changelog` 版本行 + `global.title_tag` + `global.description_tag`；
4. 25 个数据表页的元信息条 `vX.Y.Z · 25 datasets`（表数变了才动）；
5. 主题 `templates/agents.md.liquid`（同时供 `/llms.txt` 与 `/agents.md`）的 `## Persistent identifiers`；
6. 仓库 `docs/`、`render-site/`、`hf/live-README.md`、`dist/huggingface/README.md`，然后重部署 7 个镜像站 + 逐站 IndexNow。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(TEXT)
print("appended §36.119 | size:", os.path.getsize(LEDGER))
