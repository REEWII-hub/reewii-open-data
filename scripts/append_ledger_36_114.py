# -*- coding: utf-8 -*-
"""追加台账 §36.114：集合正文/meta 收紧 + 数据页下链。"""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = ROOT + r"\REEWII-外链台账-2026-12-17.md"
SEC = "§36.114"

txt = io.open(LEDGER, encoding="utf-8").read()
if SEC in txt:
    print("section exists, skip")
    raise SystemExit(0)

block = u"""
## §36.114 站内 SEO/GEO 补强：集合正文与 meta 收紧 + 数据页下链（2026-12-21）

本轮只做站内、可复算的 SEO/GEO 增量，全部走 Admin API `2026-10`，逐项有前后值。

### 1. 集合 descriptionHtml 补全（128 → 1）

- 审计基线：1,008 个集合里 **31 个正文近乎空（<20 字符）、97 个 <400 字符，合计 128 个**；656 个已含内链。
- 处理：`scripts\\bulk_collection_desc.py` 生成 127 条 90–110 词正文（排除促销集合 `on-sale-now`），每条含 **2 条内链**——本页对应的数据表页（如 `/pages/sofa-sizes`）+ 同族兄弟集合；正文按 6 种开头 / 3 种正文 / 3 种收尾句式组合，**127 条互不重复**（unique 127/127）。
- 写入：`scripts\\bulk_collection_desc_apply.py apply` → **127 次 `collectionUpdate`，`userErrors: []`，0 失败**。
- 复验：`desc<400` 由 **128 → 1**（剩余 1 个为 `on-sale-now`，促销页按名单不写）。

### 2. 集合 seo.description 收紧到 110–165 字符

- 基线：**131 条 >165 字符、78 条 <110 字符**（合计 209）。
- 处理：`scripts\\fix_collection_meta.py` 按 `标题: N pieces.` + 6 条事实性子句轮转拼装，落地 **153 条、长度 118–158 字符**。
- 写入：**153 次 `collectionUpdate`，`userErrors: []`**。
- 复验：`>165` 由 131 → **1**、`<110` 由 78 → **1**（均为促销集合 `new-in`，按名单排除）。

### 3. 事故与修复：seo.title 被清空 280 条

- 现象：首轮写入后 `no seo title` 由 0 变成 **280**。根因：`collectionUpdate` 的 `seo` 入参是整体替换，只传 `description` 会把 `title` 置空（127 + 153 = 280，数字完全对上）。
- 修复：用写入前快照 `dist\\_collections_dump.json` 回补，`scripts\\restore_collection_seo_titles.py` → **restored 280 / skipped 0 / failed 0**。
- 终态：`no seo title = 0`、`no seo description = 0`。**后续所有 collection 写入必须同时传 `seo.title`**。

### 4. 标题含 `&` 的双重转义

- 现象：`Kitchen Islands & Carts` 的 meta 在源码里呈 `&amp;amp;`，浏览器显示 `&amp;`。
- 修复：`scripts\\fix_amp_in_collection_copy.py` 把 meta 与正文里的 ` & ` 统一改为 ` and `，**62 条**，`userErrors: []`；线上 `kitchen-islands-carts` 已为 `Kitchen Islands and Carts`。

### 5. 25 个数据表页补“下游品类”内链

- 基线：25 个数据页里 **19 个对 `/collections/` 零出链**（GEO 最强资产不给商业页传权重）。
- 处理：`scripts\\link_data_pages.py apply`，每页追加一个 `<!-- rw-table-shop -->` 标记块：`<h2>Shop {品类}</h2>` + 5 个按商品数排序、按标题去重的相关集合（带件数）+ 引用页 `/pages/cite-reewii-open-data` + 总表 `/pages/open-data`。
- 写入：**25 / 25，`userErrors: []`**；幂等标记保证不重复追加。
- 线上核验：`scripts\\verify_data_page_links_live.py` → **25 / 25 PASS**（块存在、含 `/collections/`、含 cite 页）。

### 6. 商品侧抽样复核（无需改造）

- 样本 400 个商品：`descriptionHtml <400 字符` = **0**，`<50 字符` = **0**；2,186 张图 **缺 alt = 0**；`seo.title` / `seo.description` 缺失 = **0**。
- 结论：商品侧正文与图片 alt 已无缺口，本轮不动。

### 7. 线上核验（5 个集合页）

`velvet-sofas` / `jewelry-storage` / `kitchen-islands-carts` / `ornament-storage` / `leather-sofas`：正文探针、`<meta name="description">`、`/pages/` 与 `/collections/` 内链 **5/5 PASS**。

| 项 | 前 | 后 |
| --- | --- | --- |
| 集合正文 <400 字符 | 128 | 1（促销页） |
| meta >165 字符 | 131 | 1（促销页） |
| meta <110 字符 | 78 | 1（促销页） |
| 集合缺 seo.title | 0 → 事故 280 | 0 |
| 数据页零 `/collections/` 出链 | 19 / 25 | 0 / 25 |

### 8. 仍未动的 GEO 缺口

- `llms.txt`（21,702 B，Cloudflare 托管）**没有品类索引**，只有 1 个 `/collections/` 链接；改它需要 Cloudflare 部署权限，本地无 token。
- Dataverse 追平 v2.4.0 仍卡在所有权（工单 #436812）。
- 47 品牌实体复测（2026-12-22）未开跑。
"""

io.open(LEDGER, "a", encoding="utf-8").write(block)
print("appended", SEC, "| ledger size:", os.path.getsize(LEDGER))
