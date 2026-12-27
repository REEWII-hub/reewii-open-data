# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.65 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.65 集合页答案块落地（11 个）+ 首页减重实测推翻旧判断

### 一、集合页答案块：机制早在，内容为空
`layout/theme.liquid` 已 `{% render 'rw-answer-block' %}`，`snippets/rw-answer-block.liquid`（1,585 字节）只在 `collection.metafields.custom.answer_block` 有值时渲染；实测**全站 0 个集合填过这个 metafield**——也就是说这块 GEO 基建装好了两年没用过。之前脚本 `write_answer_blocks_collections.py` 里的 20 段文案对应的是**旧 handle**（如 `living-room-sofas-and-sectionals`），与现行短 handle（`sofas`/`beds`）对不上，从未生效。

**已写入并线上核验 11 个**（`custom.answer_block` 40–60 词 + `custom.answer_note` 一行口径，全部 `userErrors: []`）：

| 集合 | 词数 | 依据表 | 关键数字 |
|---|---|---|---|
| sofas | 56 | sofa-seat-room（10 行） | 三人位 84×38 in，两头各留 6 in，前 36 in 通道，茶几间距 18 in |
| sofas-by-size | 45 | sofa-seat-room | 58–120 in 宽度谱系，三人位 84 in 为常见值 |
| sectional-sofas | 46 | sofa-seat-room | L 型 120×90 in，房间宽 ≥132 in |
| beds | 58 | mattress-sizes（9 行） | 女王 60×80 in，含框 64×83 in，房 ≥124×119 in |
| storage | 47 | bookshelf-depth（10 行） | 内深 10 in，精装 6.5 in + 留 1 in，前 36 in 通道 → 46 in 进深 |
| dining-room | 48 | dining-table-room（12 行） | 48 in 圆桌坐 4，每人 24 in，抽椅 36 in / 通行 44 in |
| decor | 48 | wall-art-height（10 行） | 84 in 沙发上方，画心 55 in，缝 8 in，画宽 56–63 in |
| tables | 51 | coffee-table-room（10 行） | 84 in 沙发配 42–56 in 茶几，深 24 in |
| chairs | 46 | bar-stool-height（13 行） | 36 in 台面配 26 in 座高，42 in 吧台配 30 in，差 10–12 in |
| bath | 49 | bathroom-vanity-clearance（10 行） | 36 in 浴室柜前留 44 in；4×6 ft 盥洗室 27 in |
| bedroom | 40 | bedroom-circulation（15 行） | 女王 36 in 通径 → 132×116 in；24 in 通径 → 108×104 in |

**每条 note 的固定句式**：`Inches unless stated, cm in brackets. Source: ReeWii Open Data, <csv> (<n> rows, v2.2.0, concept DOI 10.5281/zenodo.25243603), table page <url>; verified <date>.` —— 把商品集合页与开放数据实体直接缝上，解决「集合页只会喊卖点、没有可引用结论」的老问题。

**未做**：outdoor / lighting / mirrors / clocks / cushions 这类没有对应数据表的集合，宁缺不编号，避免编数字。

### 二、首页减重：三个旧假设被实测推翻
| 指标 | 实测值 | 说明 |
|---|---|---|
| 首页 HTML | 2,379,906 字符 | 压缩后 gzip 330 KB / **br 165 KB**（Cloudflare） |
| 可见正文词数 | 5,476 | 早前记的「28,162 词」是把脚本/JSON 一起数进去了 |
| 总链接数 | 929 | 其中 /collections/ 776 个（**257 个唯一**）、/pages/ 106 个（56 个唯一） |
| `<main>` 起点 | 第 1,063,228 字符 = **44.7%** | 抓取方若按字节/字符截断，正文一个字都到不了 |
| header 体积 | 863,109 字符 = **36.3%** | 750 个链接、158 张图、167 个内联 SVG |
| header 三段 | 桌面底栏 137 KB/102 链接；桌面主导航 295 KB/272 链接；**移动抽屉 383 KB/370 链接** | 移动抽屉在桌面端也全量输出 |
| 主菜单真实规模 | main-menu 10 项 / 58 条子链；shop-by-style 14×8；全站菜单子链合计 291 | 776 个集合链接 = 同一批菜单被渲染 2–3 遍 |

**结论修正**：传输体积不是问题（br 165 KB 很健康）；问题是**解析顺序**——44.7% 的 HTML 都是导航。真正值钱的一刀是把移动端抽屉改成按需渲染（可省 383 KB，正文起点从 44.7% 降到约 28%），其次是桌面巨型菜单。

**试过但没推的**：写 `scripts/minify_header_ws.py` 做源码级 `>换行<` 折叠，实测 header.liquid 只省 0.6%、mega-menu 3.2%、mobile-mega-menu 3.5%——因为体积来自循环重复而非缩进，收益远小于风险，**未执行**（脚本保留，`--dry` 可用）。

**产物**：`scripts/measure_home_budget.py`、`home_section_budget.py`、`home_html_order.py`、`header_weight_breakdown.py`、`transfer_size.py`、`header_regions.py`、`menu_shape.py`、`answer_block_coverage.py`、`answer_block_wiring.py`、`write_answer_blocks_pilot.py`、`write_answer_blocks_batch2.py`、`verify_answer_blocks_all.py`。
"""

io.open(P, "a", encoding="utf-8").write(BLOCK)
print("appended", len(BLOCK))
