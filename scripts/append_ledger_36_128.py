# -*- coding: utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.128 2026-12-26 hub 类内容页 8 页 FAQ 上线（风格聚合 / 灵感聚合 / 房间灵感 5 页 / 实景案例聚合）

**范围**：style(14) + look(30) + tour(6) 已有 FAQ 之后，剩下 8 个"聚合型"内容页是空的：shop-by-style、inspiration（Ideas & Inspiration 首页）、inspiration-living-room / bedroom / dining-room / outdoor / home-office、customer-room-tours。这类页面是内链枢纽，AI 引擎抓不到问答就等于枢纽上没有可摘取的答案。

**做了什么**
1. `templates/page.room-tours.json` 是唯一没挂 FAQ 的模板（其余 7 个上轮已挂），本轮由 `add_style_faq.py --setup --apply` 补上 `rw_style_faq`（+112 字符，userErrors 空）。
2. 顺手修掉该模板里一条死链：CTA「Talk to an expert」原指 `/pages/interior-design-service`（404），改为 `/pages/contact`（200）。`scripts/fix_room_tours_cta.py` 幂等，可回读确认 OLD 0 / NEW 1。
3. 新建 `data/hub_faq.json`：8 页 × 5 问（对齐"5–7 条"内容规范）。答案口径全部是"可核算的数字 + 数据页内链"，不写价格：客厅沙发不超过墙宽 2/3、沙发到茶几 14–18 in、餐桌每位 24 in、餐椅后推 36 in、床侧 24–30 in、床头柜顶面距床垫顶 ±2 in、抽屉前 36 in、书桌深 24/30 in、书桌椅后 36 in、吊灯距桌面 30–36 in。链接均为当轮探针 200（38 + 25 条两批探针，唯一 404 是 /collections/bedding-bath 与 /pages/interior-design-service，已回避/修正）。
4. 写入元字段：`metafieldsSet` 1 批，userErrors 空，8/8 成功。

**线上校验**：`scripts/verify_faq.py hub_faq.json`（新写的通用校验器，传任意 data 文件即可）→ 8/8 PASS，可见 5 条 = schema 5 条 = 期望 5 条，问题文案顺序一致。

**巡检加固**：`CONTENT_FAQ_PAGES` 从 6 页扩到 9 页（新增 shop-by-style、inspiration-living-room、customer-room-tours），每日巡检会盯这 9 个内容页的可见问答与 FAQPage 一致性。

**内容页 FAQ 覆盖现状**：58 页 = style 14 + look 30 + tour 6 + hub 8。仍无 FAQ 的内容页只剩 about / contact / seasonal 这类功能页（未做，价值低于聚合页）。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
