# -*- coding: utf-8 -*-
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- 36.50 -->"

BLOCK = r"""
<!-- 36.50 -->
## §36.50 模板正文清理 收尾批（14 篇），31 → 17，可写部分清零

**批次 10（14 篇，本类型最后一批可写页面）**：camping-and-gear / garden-tools / seat-cushions-and-chair-pads / dining-and-kitchen-dining-sets / coffee-tables-mdf / furniture-sets-metal / nesting-tables / storage-cabinets-and-lockers-metal / bases-and-foundations / path-and-post-lights-step / pools-and-spa / comforter-and-bedding-sets-full / easels-and-display-racks / bed-guardrails

74–98 词，写后逐字符读回，14/14 无报错。

**标题纠错 3 处（读回一致）**
- `garden-tools`：`Garden Tools` → `Outdoor Power Equipment & Garden Tools | ReeWii`（14 件里 8 件是 1,200–5,500W 发电机，另有水泵、割草机、压路机）
- `furniture-sets-metal`：`Furniture Sets – Metal` → `Metal Patio Furniture Sets | ReeWii`（全部为户外金属桌椅/沙发套装）
- `bed-guardrails`：`Bed Guardrails` → `Outdoor Stair Handrails | ReeWii`（仅 3 件，全是 1–4 级户外台阶扶手，与床栏无关）

**模板清理总账（本次会战全部完成可写部分）**

| 阶段 | 模板页数 |
|---|---|
| 起始（本轮工程开始时） | 127 |
| 批次 8–12（前次） | 49 篇已替换 → 78 |
| 批次 5–6（本次 §36.48） | 22 篇 → 66 |
| 批次 7–9（本次 §36.49） | 35 篇 → 31 |
| 批次 10（本次） | 14 篇 → **17** |

**剩余 17 个全部属于“不应写正文”的四类，等选品规则或 301 决策**

1. 整页重复（写第二遍等于制造重复内容）：`bath-and-laundry-bathroom-storage`(66/66) / `bath-accessories-cat2`(55/55) / `bath-mats-and-rugs` / `fire-pits` / `bed-sheets-2` / `party-packs-and-favors` / `office-storage-light`(98%)
2. 选品错配（写了会放大错误）：`dining-and-kitchen`(2,946，保温饭盒) / `bedding-and-textiles-bedding-and-blankets`(1,253) / `living-room-chairs-and-seating`(415) / `home-office`(317) / `other`(252，行李箱) / `industrial-and-area-lights`(241，灯夹) / `holiday-decorations`(125，庭院喷泉) / `other-everything-else`(54，吊机气罐) / `games-and-tables`(36，一半是冥想垫)
3. 促销轮换页（商品随活动变化，写死品类即过期）：`top-deals`(50) / `featured-deals`(45)
4. 已确认要 301 的五对（见处置清单）

**全站终态（12-20 深夜实测）**

| 指标 | 数值 |
|---|---|
| 集合总数 | 1,008 |
| SEO 标题 > 60 字符 | 0 |
| 重名标题 | 0 |
| 有正文（≥60 字符） | 970 |
| 空/过短正文 | 38（选品待改） |
| 模板正文残留 | **17**（覆盖 6,349 件商品，全部为上述四类） |
| 正文首 60 字符重复组 | 24 |
| 平均正文词数 | 95.7 |
"""

c = io.open(DOC, encoding="utf-8").read()
if MARK in c:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    c = io.open(DOC, encoding="utf-8").read()
    print("appended, len=%d, ctrl=%d" % (len(c), len([ch for ch in c if ord(ch) < 32 and ch not in "\n\r\t"])))
