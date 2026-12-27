# -*- coding: utf-8 -*-
"""在 REEWII-外链台账 追加 §36.125：GEO 入口无障碍化 + 首页 FAQ + llms.txt 交易事实 + 巡检第 10 组断言。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(ROOT)
LEDGER = os.path.join(BASE, "REEWII-外链台账-2026-12-17.md")

SEC = u"""
## §36.125 GEO 入口无障碍化：放开 AI 爬虫、首页 FAQ、llms.txt 交易事实、巡检新增 GEO 断言（2026-12-25）

### 1. 全站非商品页 schema 覆盖体检（新脚本 `scripts/audit_geo_pages.py`）

- 范围：首页 1 + 全部 pages 125 + articles 抽样 80（全量 599）+ collections 抽样 80（全量 1008），共 286 页，抓取 286/286 成功。
- 结论：
  - **collections 80/80 全绿**：CollectionPage + ItemList + BreadcrumbList + FAQPage 四项齐备。
  - **articles 80/80 全绿**：BlogPosting + BreadcrumbList + FAQPage + WebPage。
  - **pages 125 页**：BreadcrumbList 123/125（缺 contact、seasonal 两页）；FAQPage 48/125；WebPage 仅 18/125（余 107 页只有 Organization/WebSite 全站节点）。
  - **首页**：WebPage + ItemList + Organization + WebSite 有，但**无 FAQPage**——品牌类问题（发货地/运费/退货）之前只能靠正文，AI 摘录不到结构化问答。
- 输出：`dist/geo_page_schema_audit.json`（逐 URL 的 types / faq_schema_q / words）。

### 2. robots.txt：解除两个 AI 爬虫的整站封锁（`scripts/fix_robots_allow_ai.py`）

- 改前：`Bytespider`（字节 / Doubao）、`meta-externalagent`（Meta AI）都是 `Disallow: /`，其余 12 家 AI 爬虫（GPTBot、OAI-SearchBot、ClaudeBot、Claude-User、Claude-SearchBot、PerplexityBot、Google-Extended、Applebot-Extended、CCBot、Amazonbot 等）已放行。
- 改后：两个 UA 改为与其它爬虫一致的白名单式规则（`Allow: /` + 禁 /admin /cart/ /checkout /checkouts/ /orders /account /services /sf_*）。
- 落点：主题 `templates/robots.txt.liquid`（6,921 → 7,212 字符），原件备份 `theme_snapshot/pdp/_original__templates__robots.txt.liquid`。
- 线上复验：robots.txt 200 / 7,212 字符，`仍全站禁的 UA = []`。
- 影响：字节系（Doubao / TikTok 搜索）与 Meta AI 现在能抓取并引用站内内容，这是 GEO 最前置的一步。

### 3. PDP Product schema 描述质量（`scripts/fix_robots_allow_ai.py` 同期修）

- 病：`snippets/rw-product-schema.liquid` 的 description 用 `strip_html` 后直接 `truncate: 900, ''`——HTML 实体（`&quot;`）原样进 schema，且在词中间硬截断。
- 修：先解实体（&quot; &#39; &apos; &lt; &gt; &rsquo; &ldquo; &rdquo; &ndash; &mdash; &amp; &nbsp;），再 strip_html + 压空白；超 700 字符时按句号边界回退到最后一个完整句子，回退失败才 `truncate: 700, '...'`。
- 线上复验（3 个商品页）：description 623 / 511 / 511 字符，`含 HTML 实体 = False`，结尾均为完整句子。

### 4. 首页 FAQ：可见问答 + FAQPage 结构化数据（`scripts/add_home_faq.py`）

- 用主题自带 `faq` section（`enable_microdata_schema: true` 时自出 FAQPage），插到首页末尾（`flow` 与最后 promo grid 之后、footer 之前），section id `rw_home_faq`。
- 6 个品牌级问题：发货地与时效 / 是否免运费 / 退货政策 / 卖什么 / 买前能否查尺寸（引到 open-data 25 张表）/ 能否批量采购（引到 bulk-order）。
- **踩坑**：这批 JSON 模板是老式带 `block_order` 的结构，只写 `blocks` 不写 `block_order` 时 section 会渲染但 blocks 全丢，schema 变成 `"mainEntity": []`。补 `block_order` 后正常。
- 线上复验：首页 FAQPage 1 个、问题 6 条、可见标题与问题句均在 HTML 中（位置 2341717 < footer 2358956，独立 shopify-section，page-width 容器）。

### 5. llms.txt / agents.md 补「交易事实」段（`scripts/add_agents_md_service_facts.py`）

- `/llms.txt`、`/agents.md`、`/llms-full.txt` 同源，都吃主题 `templates/agents.md.liquid`（24,842 → 26,265 字符）。
- 原文件只有数据侧信息（数据集 25 张、DOI、CC BY 4.0），**完全没有**免运费、30 天退货、时效、保修这些 AI 最常被问的交易事实。
- 新增 `## Shipping, returns and service facts`：El Monte CA 发货、仅美国、USD、全美免运费无门槛、处理 1–3 个工作日 + 快递 3–7 个工作日、大件本地配送伙伴电话预约、三档配送（Front Door / In-Room / White Glove）、30 天退货换货（首次换货运费免）、1 年制造商保修、尺寸数据入口。
- 口径与 PDP FAQ、首页 FAQ、Product schema 的 MerchantReturnPolicy / shippingDetails 完全一致。

### 6. 巡检加固：第 10 组断言 `geo_entry_issues()`

`scripts/check_version_consistency.py` 新增 GEO 入口断言，报告 JSON 增 `geo_entry` 字段：

1. robots.txt 里不得有任何 UA 被 `Disallow: /` 整站封锁；GPTBot / OAI-SearchBot / ClaudeBot / PerplexityBot / Bytespider / meta-externalagent 必须各有 `Allow: /`。
2. 首页必须正好有一个可解析的 FAQPage，问题数 ≥ 5，且问题文案必须真的出现在 HTML（防 schema 与可见内容不一致）。
3. `/llms.txt` 必须含 `## Shipping, returns and service facts` 与四条事实（免运费无门槛 / 30 天 / 保修 / 发货地）。
4. `sitemap.xml` 必须可读且含 products / collections / pages 分片（带一次重试）。

### 7. 本轮全绿复核

- 站内：28 页 28/28 PASS（v2.4.0 / 25 表 287 行）。
- PDP 图片抽样：3/3 PASS；场景卡片与描述图片断言无回退。
- 站外：9/10 PASS，仅 Kaggle FAIL（账号归属 REEWIShop 无编辑权，待 token）。
- GEO entry：PASS。
- 报告：`dist/version_consistency.json`（含 `geo_entry`）、`dist/geo_page_schema_audit.json`。

### 8. 待办（未做，需确认）

- pages 里 107 页没有 WebPage 节点、77 页没有 FAQPage（style-* / look-* / inspiration-* / room-tour-* 这批内容页占大头）。
- `/pages/contact`、`/pages/seasonal` 缺 BreadcrumbList。
- 外站实体信号（LinkedIn / Dev.to / Wikidata / sameAs 补齐，任务 #16）仍未动。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(SEC)
print("appended", len(SEC), "chars ->", LEDGER)
print("now bytes:", os.path.getsize(LEDGER))
