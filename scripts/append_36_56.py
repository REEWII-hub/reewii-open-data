# -*- coding: utf-8 -*-
"""§36.56 — DOI 核验、版本历史页、页面重量实测"""
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.56 -->"
BLOCK = r"""

<!-- §36.56 -->
## §36.56 DOI 核验通过 + 版本历史页上线 + 页面重量实测（2026-12-20 夜）

### 1) 两个 DOI 的真实内容已核验（DataCite API，绕开 zenodo.org DNS 与 figshare 403）

用 `https://api.datacite.org/dois/<doi>` 取元数据，三条全部 findable：

| DOI | 标题 | 版本 | 内容 |
|---|---|---|---|
| 10.5281/zenodo.25243603 | ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0) | 2.2.0 | 24 datasets；IsVersionOf GitHub tag v2.2.0；HasVersion 10.5281/zenodo.25290889、25243604 |
| 10.6084/m9.figshare.35336998 | ReeWii Open Data: US Furniture Sizing & Clearance (16 tables, CC BY 4.0) | 无 | **只有 16 张表**，32,027 bytes，是 2.0.0 时期的快照 |
| 10.7910/DVN/QESCI5 | ReeWii Open Data: US furniture dimension and clearance datasets, v2.2.0 | 2.2.0 | 25 个文件（24 CSV + markdown），275 行 |

**这解释了此前的版本困惑**：站点 24 个数据集页面写 "Version 1.0.0" 指的是**单个数据集**的版本（每个页面 Version history 表里 1.0.0 = 该表首次发布，行数正确），而 bundle 已经到 2.3.0。两者不冲突，但站上从未把 bundle 版本写出来，所以外部看起来像"站点还在 1.0.0"。

GitHub releases 实测（api.github.com）：v1.0.0 (12-15 09:25, 4 datasets/54 rows) → v1.1.0 (10:53, 5/66) → v1.2.0 (12:38, 6/80) → v1.3.0 (12:59, 7/90) → v1.4.0 (14:11, 8) → v2.0.0 (14:29, 16/170) → v2.2.0（DOI 存款版, 24/275）→ **v2.3.0 (12-17 08:13, 24 tables/275 rows，只加静态 explorer 与字段文档，数据未变)**。

### 2) 新建 `/pages/open-data-changelog`（已发布）

id 见页面列表；正文 7,331 字符，沿用引用页的 `.ct` 样式。内容：short version 答案块（24 datasets / 275 rows / bundle 2.3.0 / DOI 存款 2.2.0）、8 个版本的 release 表（版本、UTC 时间、数据集数、行数、改了什么）、"三个版本各自是什么"（bundle / DOI deposit / 单数据集）、永久标识表（Zenodo、Dataverse、figshare 16 表警示、GitHub、PyPI、Catalog）、变更口径（correction / withdrawal / documentation release / verification 四类）、更正接收方式、下次复核时间（2027-01）。

SEO 元字段：title "ReeWii Open Data changelog: 8 releases, 24 datasets, 275 rows"，description 写明 4→24 表、54→275 行、2.2.0 DOI。

### 3) 引用页版本口径修正

`/pages/cite-reewii-open-data` 改动三处：meta 行改为 "Dataset version 1.0.0 each · bundle release 2.3.0"；目录单行引用从 `v1.0.0` 改为 `bundle release v2.3.0 (2026-12-17)`，并补一句"要 DOI 就引 2.2.0（同 24 表 275 行）"；"Permanent identifiers and mirrors" 列表换成带版本列的表，明确 **figshare 只有 16 表，不能拿来引 24 表全集**。正文 14,567 字符。

目录页 `/pages/open-data` 引用行后补 "Release history — 8 releases, 4 to 24 tables, which version to quote"；`templates/agents.md.liquid` 的 How to cite 段后再补一行 release history（含 v1.0.0→v2.3.0 的完整口径），已上传，线上 `/agents.md` 17,695 字符含该链接。

线上复核：changelog / cite / agents.md 三个 URL 全 200，`open-data-changelog` 链接、`2.3.0`、`16 tables` 警示串均命中。

### 4) 页面重量实测（推翻旧口径）

| 指标 | 首页 | 集合页 /collections/dressers |
|---|---|---|
| HTML 总字符 | 2,462,304 | 3,148,233 |
| header（每页同一份） | **876,027（36%）** | **876,027（28%）** |
| 内联 `<svg>` | 371,086（407 个） | 656,695（761 个） |
| 内联 `<style>` | 252,953（362 块） | 116,354（147 块） |
| 内联 `<script>`（多为 Shopify/app 注入） | 179,098（96 块） | 283,002（143 块） |
| 正文可读词数（去 header/footer/script） | **5,020** | **6,433** |

旧口径"首页 28,162 词"把导航与 JS 一起算了；真实正文 5.0k / 6.4k 词，属健康区间，**不需要"正文下沉"**。真正的重量在 header：747 个 `<a>`（其中 659 条指向 /collections，239 个唯一集合）、158 个 `<img>`（同一张图重复渲染最多 26 次）、srcset 每人 5 档、164 个内联 svg。header 是结构性重复，砍它等于改导航信息架构（例如每个面板只留 12 条 + View all，链接预算 659 → ~150），属于会改变用户可见导航的决策，本轮**未动**。

### 未决

- 导航瘦身要不要做（659 条集合链接 → 约 150 条），需要拍板，且改完要在桌面/移动两端肉眼验。
- `figshare` 只有 16 表：`/llms.txt` 由 Cloudflare 侧返回、改不了，若其中把 figshare 当全集镜像则仍是错的，需人工确认那段文案。
- 5 对重复集合仍是"301 已建、旧 URL 仍 200"，等 `write_publications` 或后台取消 Online Store 勾选。
"""
txt = io.open(P, encoding="utf-8").read()
if MARK in txt:
    print("marker exists, skip")
else:
    io.open(P, "a", encoding="utf-8").write(BLOCK)
    print("appended, chars ->", len(io.open(P, encoding="utf-8").read()))
