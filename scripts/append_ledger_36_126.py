# -*- coding: utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.126 2026-12-25 look / tour 36 页 FAQ 上线 + 巡检新增内容页 FAQ 断言

**背景**：§36.125 只给 style 14 页补了 FAQ。look（30 页）+ room-tour（6 页）这两类内容页仍是纯图册、零 FAQ、零 FAQPage，AI 引擎抓到的是"没有可摘录答案的图片墙"。

**做法**：复用 §36.125 的基础设施，没有新建模板。
- `snippets/rw-style-faq.liquid`（可见 FAQ + FAQPage JSON-LD，数据源 `page.metafields.custom.faq_json`）已挂在 `page.look.json` / `page.tour.json` 两个模板上，本轮只写数据。
- `scripts/add_style_faq.py` 扩展 `--data <file>` 参数：`style_faq.json` 的键是风格 slug（自动补 `style-` 前缀），其它数据文件（如 `look_tour_faq.json`）的键直接当页面 handle。
- 新建 `data/look_tour_faq.json`：30 个 look + 6 个 room-tour，每页 3 问。答案口径：尺寸怎么定（给到具体数据页）、这个风格/场景适合什么户型、怎么搭配不踩坑；不写价格，内链只用已验证 200 的集合与数据页（boho / modern / french-country / shabby-chic 四个风格集合是 404，一律改链房间集合 living-room / bedroom / dining-and-kitchen）。
- 写入：`metafieldsSet` 分 4 批，userErrors 全空，36/36 成功。

**线上校验**：`scripts/verify_look_tour_faq.py`（清代理直连抓取）→ 36/36 PASS，判定标准是"页面可见问答条数 = FAQPage.mainEntity 条数，且问题文案顺序完全一致"，防的是可见问答和 schema 不一致这种最容易被判作弊的形态。

**巡检加固**：`scripts/check_version_consistency.py` 的 `geo_entry_issues()` 新增第 4 项断言 `CONTENT_FAQ_PAGES`——抽样 6 个内容页（style-japandi、style-scandinavian、look-br-the-slow-morning、look-ho-small-space-studio、look-od-golden-hour-lounge、room-tour-mayas-sunlit-oakland-living-room），要求可见问答 ≥3 条且 FAQPage 条目与可见问答逐条一致。以后谁改坏这几页的 FAQ，每日巡检直接 FAIL。

**当日巡检结果**：站内 28/28 PASS；PDP 抽样 3/3 PASS；站外 9/10（仅 Kaggle FAIL，账号归属问题未变）；GEO entry PASS（含新增内容页断言）；退出码 1 仅因 Kaggle。

**统计口径**：内容页 FAQ 覆盖 14（style）+ 30（look）+ 6（tour）= 50 页。`inspiration` 系列 6 页 + `shop-by-style` 已挂模板但未写数据，缺数据时 snippet 不输出任何内容（不产生空 FAQPage）。

**遗留**：style 页 4 问、look/tour 页 3 问，低于"FAQ 5–7 条"的既有内容规范，是否补足待定。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
