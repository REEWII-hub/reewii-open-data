# -*- coding: utf-8 -*-
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- 36.48 -->"

BLOCK = r"""
<!-- 36.48 -->
## §36.48 模板正文清理 五至六批（10 + 12 篇），127 → 66

**批次 5（10 篇）**：ottoman (99) / spotlights-capsule (87) / vacuum-parts-and-accessories (87) / mermaid-cosplay (84) / ottoman-large (82) / mermaid-costume-set (82) / tufted-ottomans (81) / sectional-and-sofa-parts (79) / living-room-stools (76) / ottoman-square (74)

**批次 6（12 篇）**：storage-cabinets-and-lockers-kitchen (20) / blankets-and-throws-electric (96) / artificial-plants-and-trees-greenery / storage-cabinets-and-lockers-wall / planters-and-pots / baskets-bins-and-chests / trundle-beds / bar-and-bistro-tables / diffusers-and-oils / dried-and-preserved-flowers / bedroom-mattresses-and-bases / balloons-letter

写作前对 22 个集合逐个用 `collectionByHandle` 抽 12–18 件真实商品核对选品，结果：
- **跳过**：`bar-tools-and-glassware`（里面是 LED 灯串、圣诞灯夹，完全错位）、`desk-lamps`（内容是焊接台/钳子/胶枪，属工具而非灯具）。
- **改标题**：`living-room-ottomans-chaises` → `Chaise Lounges`（24 件全是贵妃椅/坐卧两用长椅，一个脚凳都没有）；`storage-cabinets-and-lockers-kitchen` → `Pantry Cabinets`（内斗是 20 件食品储藏柜，标题说的"储物柜/储物箱"与实际不符）。两处走 `metafieldsSet` 写 `global.title_tag`，读回一致。
- **批次内互换**：`spotlights-capsule`（内容是一期一色的胶囊灯）与 `spotlights`（按 E26/E27 螺口选）正文按商品实况对调后写入，避免名实不符。
- **验证后写入**：`blankets-and-throws-electric` 与已写的 `bedding-and-textiles` 前 250 件重叠仅 27/96（28%），属电热毯独立品类，可以写；此前担心的"同批毯类"不成立。

写作口径不变：70–90 词美式英文，只写可核实的规格（尺寸、盎司、GSM、承重、小时数、瓦数），不写价格、不做无据宣称，结尾一条可执行的测量或安装提醒。12 篇全部写后读回逐字符比对，0 报错。

**当前全站状态（本轮末实测）**

| 指标 | 数值 |
|---|---|
| 集合总数 | 1,008 |
| SEO 标题 > 60 字符 | 0 |
| 重名标题 | 0 |
| 有正文（≥60 字符） | 970 |
| 空/过短正文 | 38（选品待改） |
| 模板正文残留 | **66**（覆盖 8,034 件商品） |
| 正文首 60 字符重复组 | 33 |
| 平均正文词数 | 97.4 |

模板残留里仍不可直接写的：`dining-and-kitchen` (2,946, 保温饭盒) / `bedding-and-textiles-bedding-and-blankets` (1,253) / `living-room-chairs-and-seating` / `party-packs-and-favors` (61% 重复) / `bath-mats-and-rugs` (100% 重复) / `fire-pits` (100% 重复) / `holiday-decorations` (喷泉) / `bed-sheets-2` (疑似重复) / `home-office` (与 desks 页同批) / `other` (行李箱) / `industrial-and-area-lights` (灯夹) / `bar-tools-and-glassware` (灯串) / `desk-lamps` (工具)。
"""

c = io.open(DOC, encoding="utf-8").read()
if MARK in c:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    c = io.open(DOC, encoding="utf-8").read()
    bad = [ch for ch in c if ord(ch) < 32 and ch not in "\n\r\t"]
    print("appended, len=%d, ctrl chars=%d" % (len(c), len(bad)))
