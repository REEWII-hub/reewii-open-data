# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.67 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.67 AEO 基线记分板 + 首发两页补 GEO 缺口（prompt 49 / 50）

**一、基线记分板。** 把 `reewii-aeo-baseline-log.csv` 已填的 19 行（Gemini 10 / ChatGPT 9）整理成 `reewii-aeo-baseline-scoreboard-2026-12-20.md`。结论三条：

1. **引用入口分裂且互补**：Gemini 认「数据集 / 品牌实体」（41/42/47/48 仅它给），ChatGPT 认「引用格式 / 许可 / 免费库」（43/46 仅它给）。43 那条 ChatGPT 直接引 `github.com/REEWII-hub/reewii-open-data`，说明 §36.64 的 README DOI 抬头在 ChatGPT 侧已生效。
2. **品牌实体在 ChatGPT 侧为空**：问 47「what is ReeWii」、48「how many datasets」，`competitor_cited = none named`。28 条 sameAs 补不了，只能靠 Reddit / Quora 第三方语境。
3. **49、50 是纯内容缺口**：两个引擎都答，引的是 ada.gov、US Access Board、Dimensions.com、Trig Modern，站内没有对应落点。

**二、首发两页（新建，未动主题）。**

| 页 | handle | 页 id | 正文词数 |
|---|---|---|---|
| 公寓净空速查表 | `/pages/apartment-furniture-clearance-chart` | 173693763878 | 1,509 |
| ADA 与设计惯例对照 | `/pages/ada-vs-design-guideline-clearance` | 173693796646 | 1,251 |

- 版式：复用 `/pages/sofa-sizes` 的 `.rw-d` 样式块（8,546 字符原样注入），与 27 个数据页视觉一致；含 `Catalogue release v2.3.0 — data v2.2.0` 版本块、Cite as、四路镜像链接。
- 数据：`furniture-clearances`（23 行）、`bedroom-circulation`（15）、`dining-chair-pullout`（14）、`dining-table-room`（12）、`sofa-seat-room`（10）。**行数由脚本从 CSV 计数后写入正文，不手写。**
- 页 A 主表：11 条净空规则（C01 36 in 通道、C04/C05 30×48、R01 24/30、R02 18/24、R03 14/18、R04 30/36、R05 36、R10 24/30、R12 30/36、R13 24/30、R07 30/36）；第二表按房间尺寸给「24 in 走道下最大床」（R15/R09/R11/R12/R13/R14），第三段落接沙发 96 in 墙 + 74/110 in 进深（S03）与餐桌 120 in 房长（D03）。
- 页 B 主表：9 行 ADA↔惯例对照，最大信号是 **36 in 标准橱柜面高于 ADA 902.3 的 34 in 上限 2 in**（B01 vs C06），以及 **餐桌边到墙 60 in vs 42 in 差 18 in**（P09 vs P05）。
- SEO：两页 `global.title_tag` / `global.description_tag` 已写（134 / 139 字符，未顶到 160）。
- 内链：`furniture-clearance-dimensions`（60,231 → 60,484 字节）与 `bedroom-circulation`（48,909 → 49,162）各加一段回链，插在 `rw-d-mirrors` 之前；两页备份在 `dist\shopify-backup\page-*.html.bak`。

**三、踩坑记录（重要）。**
- 净空表页的真实 handle 是 `furniture-clearance-dimensions`，不是 `furniture-clearances`（后者 404）。新建页初版里写了 4 处错链，`fix_gap_page_links.py` 已全量替换，线上复查 `bad-link leaked = 0`。
- `GET /admin/api/{ver}/pages.json?page=N` 返回 400：当前版本 pages 端点只吃 `limit` + `page_info` 游标，`page` 参数已废。
- 两页各 46–48 条内链全量 HTTP 200（含导航与页脚输出）。

**四、待办承接。** baseline 里 Perplexity / Copilot 仍 0 条（要登录）；页 B 的「ADA 是否适用」用词已按「public accommodations / commercial facilities + 私宅不是检查对象」保守表述，未做法律结论。
"""

io.open(P, "a", encoding="utf-8").write(BLOCK)
print("appended", len(BLOCK))
