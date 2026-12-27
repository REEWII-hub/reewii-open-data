# -*- utf-8 -*-
"""Append section 36.141 to the ReeWii link ledger."""
import io

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TEXT = """
## §36.141 2026-12-26 GEO 内容层与集合页质量收口（第二轮）

**新增文章（含头图）**
- `/blogs/all-about-home-decoration/will-it-fit-doorway-stair-elevator-checklist`，Article `gid://shopify/Article/616380104998`，2026-12-26T14:27:36Z 发布。
- 结构：三步测量（件—路线—三测试）+ 4 行「救命手法」表 + 电梯 cab 深度提示 + IRC/ADA 免责段 + 内链 3 枚计算器/数据集/决策页；6 问 FAQ 双格式元字段（`custom.faq` + `custom.faq_json`，`faq_in_body=false`）。
- 头图：生成 → stagedUploadsCreate(IMAGE) → fileCreate → `gid://shopify/MediaImage/48122901070118` → articleUpdate `image{url,altText}`，线上 `reewii-fit-check-hero` 热链 11 处。
- 复核：BlogPosting 1 / WebPage 1 / FAQPage 1（Question 6）/ BreadcrumbList 1 / Organization 3 / datePublished·dateModified·author 各 1。

**博客正文下方「sizing tools」工具条（全站生效）**
- 新文件 `sections/rw-blog-tools.liquid`（3,879 字符，含 schema + 4 个 preset block）；`templates/article.json` 追加 `rw_blog_tools`（1,360 字符，回读 4,827 含自动注释头）→ 所有文章页统一出现 4 张工具卡（3 计算器 + 过门数据集）。

**llms 两层同步加料**
- `/llms.txt` 索引层 7,092 → 8,824 字符：新增 `## Quick answers`（5 条可引用答案：36 in 沙发 vs 32 in 门、最窄门径、90° 转角圆 91 in、84 in 沙发配 6×9 地毯、32 in 门实测 31.5 in）与 `## Guides`（新文章入口）。线上 8,627 字符 / 71 行 / 45 链。
- `/llms-full.txt` 源 `templates/agents.md.liquid` 26,265 → 27,495：新增 `## Calculators and guides` 段（3 计算器 + 指南 + 两条可直接引用的事实）。

**计算器页回链**
- `snippets/rw-door-calc.liquid` 14,433 → 14,695：末尾加「Full walkthrough」链接指向新文章（`rwd-read` 线上渲染 1）。

**集合模板遗留 FAQ 标题错配（3 处真缺陷）**
- `collection.outdoor.json`：`FAQ For Home Office` → `FAQ For Outdoor`；
- `collection.bedroom-furniture.json`：`FAQ For Living Room Furniture` → `FAQ For Bedroom Furniture`；
- `collection.kitchen.json`：`FAQ For Home & Kitchen Cleaning` → `FAQ For Kitchen`。
- 全量复核 43 个集合模板：19 个带旧 `faq` 区块，其 `enable_microdata_schema=false`（不产出第二个 FAQPage，与 `rw-collection-faq` 无冲突）。

**19 个模板旧 FAQ 标题统一改名**
- `FAQ For X` → `X buying notes`（6 批 themeFilesUpsert，`userErrors []`）；目的是避免同页两个「FAQ」区块读起来重复，元字段 FAQ（`Frequently asked questions`）仍是唯一 FAQ 与唯一 FAQPage 来源。

**集合页 FAQ 去重写（37 个集合，6 问/页）**
- 起因：全站 1,008 个集合都有 `custom.faq_json`，但只有 88 组不同答案，最大一组被 111 个集合共用 → 模板化重复。
- 第一批 13 个：sofas、beds、living-room、bedroom、furniture、outdoor、dining-kitchen、home-office、chairs、tables、decor、storage、lighting。
- 第二批 12 个：office、kitchen、bedroom-furniture、mirrors、tv-entertainment-furniture、desks-worksurfaces、office-chairs、cabinets、display-shelving-etageres、storage-benches、coat-racks、indoor-fireplaces-accessories。
- 第三批 12 个：sectionals、loveseats、ottomans、benches、nightstands、bedroom-sets、dining-tables、dining-chairs、bar-stools、bathroom、bedding、wall-decor。
- 口径：全部改为带数字的类目专属问答（24 in 每餐位、36 in 走道、42 in 岛台过道、10–12 in 凳面高差、57–60 in 挂画中心、1.6× 电视对角线等），答案与数据集/计算器同源；全部走 `metafieldsSet`（`userErrors []`），线上抽检 sofas/lighting/decor 三页新问句均命中。

**商品描述 14→30 天批量完成**
- `dist/pdp_14to30_done.txt` 达 **13,210 / 13,210**（全站 46,126 个商品中命中 28.6%），10 并发直发 `productUpdate`，无 bulk operations（Access denied）。
- 抽检 20 个商品：`14 days` 0 命中、`30 days` 20/20 命中（bad 0/20）。

**集合 H1 缺失收口（living-room）**
- 现象：`/collections/living-room` 线上 0 个 H1（banner 降级为 h2、hero 因缺 `hero_image_1/2` 未渲染）。
- 改三处：`snippets/rw-collection-hero.liquid` 5,004 → 5,311（无头图也渲染文案块 H1 + `rw-chero--text` 单列样式，media 区块单独判空）；`layout/theme.liquid` 21,693 → 21,729（hero 分支加 `living-room` 后缀）；`templates/collection.living-room.json` banner `heading_tag` h2。
- 复核：`/collections/living-room` H1 = 1（"Living Room"）。

**待复核**
- 43 个集合模板 × 每后缀一页的 H1 全量复核正在后台跑（`scripts/verify_h1_html_all.py` → `dist/coll_h1_full.json`）。
- 三枚计算器仍未进 `sitemap_pages_1.xml`（Shopify 重生成周期）。
"""

with io.open(P, "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT), "chars")
