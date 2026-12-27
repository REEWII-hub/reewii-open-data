# -*- coding: utf-8 -*-
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- 36.49 -->"

BLOCK = r"""
<!-- 36.49 -->
## §36.49 模板正文清理 七至九批（12 + 11 + 12 篇），66 → 31

**批次 7（12 篇）**：ornaments-ball / bathroom-storage / picture-and-display-lights / wearable-blankets-kids / lighting-bulbs-and-accessories / wreaths-garlands-and-swags-swag / bath-pillows / platform-beds-king / office-storage-light / candleholders-and-lanterns-candlestick / string-and-led-strip-lights-solar / pillow-inserts

**批次 8（11 篇）**：novelty-lamps-salt / novelty-lamps-disco / bedroom-furniture-sets-full / path-and-post-lights-umbrella / doormats / security-and-flood-lights-spotlight / accent-tables / security-and-flood-lights-flood / greenhouses-and-raised-beds / pendant-drops-and-finials / furniture-sets-wood

**批次 9（12 篇）**：artificial-plants-and-trees-hanging / comforter-and-bedding-sets-twin / candles-taper / candles-tealight / curtains-and-blinds / slipcovers-recliner / party-packs-and-favors-favor / toppers-and-protectors / candles-birthday / security-and-flood-lights-exit / ornaments-glass / photo-albums

三批均先抽 14 件真实商品核对选品再写，70–98 词，写后逐字符读回，37/37 无报错。

**标题纠错 3 处（`metafieldsSet` 写 `global.title_tag`，逐条读回）**
- `pendant-drops-and-finials`：`Pendant Drops & Finials` → `Personalized Christmas Ornaments | ReeWii`（内斗全是定制照片挂饰，原名是分类法残留）
- `furniture-sets-wood`：`Furniture Sets – Wood` → `Wood Patio Furniture Sets | ReeWii`（14 件全为户外相思木餐桌/吧台/谈话组）
- `office-storage-light`：`Office Storage – Light` → `Light Clips & Cord Organizers | ReeWii`（内容为灯串收纳盒、迷你灯夹、扎带、延长线绕线器）

**新增重复页（待 301 决策，未执行任何删除）**

| 对比 | 件数 | 重叠 | 判定 |
|---|---|---|---|
| `bathroom-storage` / `bath-and-laundry-bathroom-storage` | 66 / 66 | 66（100%） | 完全重复，建议 301 → `bathroom-storage`（已写正文） |
| `bath-accessories-cat2` ⊂ `lighting-bulbs-and-accessories` | 55 / 63 | 55（100%） | 名为浴室配件、实为灯饰配件，建议 301 → `lighting-bulbs-and-accessories` |
| `office-storage-light` / `holiday-light-storage` | 57 / 76 | 56（98%） | 近重复；两侧已分别按"灯夹收纳"与"灯串收纳"写出不同正文与标题，暂并列为待合并候选 |

**新增选品错配（暂不写正文）**
- `other-everything-else`：发动机吊机、气罐、红外桑拿箱、海盗套装、蜡砂混装，无主题。
- `games-and-tables`：14 件里 6 件是游戏桌（扑克/台球/三合一），其余是冥想坐垫、荧光棒、塔罗布、儿童电车、烧烤推车。

**当前全站状态（本轮末实测）**

| 指标 | 数值 |
|---|---|
| 集合总数 | 1,008 |
| SEO 标题 > 60 字符 | 0 |
| 重名标题 | 0 |
| 有正文（≥60 字符） | 970 |
| 空/过短正文 | 38 |
| 模板正文残留 | **31**（覆盖 6,563 件商品） |
| 正文首 60 字符重复组 | 26 |
| 平均正文词数 | 96.2 |

31 个残留中不可直接写的：`dining-and-kitchen`(2,946) / `bedding-and-textiles-bedding-and-blankets`(1,253) / `living-room-chairs-and-seating`(415) / `home-office`(317) / `other`(252) / `industrial-and-area-lights`(241) / `party-packs-and-favors`(143) / `holiday-decorations`(125) / `bed-sheets-2`(125) / `bath-mats-and-rugs`(121) / `fire-pits`(105) / `office-storage-light`(57，近重复) / `other-everything-else`(54) / `games-and-tables`(36) / `top-deals` / `featured-deals`（促销页，无固定品类）。
"""

c = io.open(DOC, encoding="utf-8").read()
if MARK in c:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    c = io.open(DOC, encoding="utf-8").read()
    print("appended, len=%d, ctrl=%d" % (len(c), len([ch for ch in c if ord(ch) < 32 and ch not in "\n\r\t"])))
