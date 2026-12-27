# -*- coding: utf-8 -*-
"""追加 §36.89：答案块 batch 47–48（20 块），覆盖率 441 -> 461。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

R47 = [
 ("fire-pits", 105, "furniture-clearances.csv (23)", "/pages/furniture-clearances", 46),
 ("clothes-racks", 99, "laundry-clearance.csv (13)", "/pages/laundry-clearance", 43),
 ("storage-cabinets-and-lockers-kitchen", 97, "closet-aisle.csv (15)", "/pages/closet-aisle", 42),
 ("wreaths-garlands-and-swags-garland", 93, "wall-art-height.csv (10)", "/pages/wall-art-height", 44),
 ("blankets-and-throws-electric", 96, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 46),
 ("candlestick-holders", 99, "定性（无表）", "—", 44),
 ("outdoor-cooking", 96, "定性（无表）", "—", 44),
 ("book-lights", 95, "定性（无表）", "—", 44),
 ("baking-pastry-utensils", 94, "定性（无表）", "—", 41),
 ("path-and-post-lights-post", 93, "定性（无表）", "—", 46),
]
R48 = [
 ("black-light-fixtures", 91, "lighting-placement.csv (12)", "/pages/lighting-placement", 44),
 ("standard-bed-frames-kids", 90, "bedroom-circulation.csv (15)", "/pages/bedroom-circulation", 44),
 ("tabletop-lighting", 89, "lighting-placement.csv (12)", "/pages/lighting-placement", 43),
 ("trundle-beds", 84, "furniture-clearances.csv (23)", "/pages/furniture-clearances", 47),
 ("throw-pillows-and-covers", 92, "定性（无表）", "—", 43),
 ("throw-pillows", 91, "定性（无表）", "—", 43),
 ("floor-pillows", 92, "定性（无表）", "—", 42),
 ("artificial-plants-flowers", 92, "定性（无表）", "—", 43),
 ("artificial-plants-and-trees-greenery", 91, "定性（无表）", "—", 40),
 ("pet-friendly-sofas", 88, "定性（无表）", "—", 42),
]

L = ["", "## §36.89 答案块 batch 47–48（20 块）：覆盖率 441 → 461 / 1,008（45.7%）", "",
     "两批各 10 块全写、`userErrors: []`、线上 5/5 + 5/5 PASS；重扫 `collections 1008 | with answer_block 461`，无块集合 547。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for h, c, tb, pg, w in R47:
    L.append("| 47 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
for h, c, tb, pg, w in R48:
    L.append("| 48 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
L += ["",
      "**新引用的两张表**：`laundry-clearance`（27 宽 / 30 深 / 侧 1 / 后 6 / 前 36）、`closet-aisle`（单杆 24 挂 + 36 通道 = 60；双面对开 42 in 通道）。其余沿用 `wall-art-height` 的壁炉路线（48 高台 + 8 in 间隙 → 中心 71）、`mattress-sizes` 的 split king 双 half 38×80、`bedroom-circulation` 的 twin 110×111、`furniture-clearances` 的床尾 18–24 与茶几 14–18。", "",
      "**词数下限两次拦下**：batch 47 首检 `storage-cabinets-and-lockers-kitchen` 37 词、`wreaths-garlands-and-swags-garland` 38 词、`blankets-and-throws-electric` 37 词；batch 48 首检 `trundle-beds` 38、`throw-pillows-and-covers` 39、`throw-pillows` 38、`artificial-plants-flowers` 37、`pet-friendly-sofas` 35。逐条补句到 40–47 词后才放行，没有一条带病上线。", "",
      "**说明**：`fire-pits`（105）与 batch 42 的 `outdoor-and-garden-fire-pits-and-grills` 是两个不同句柄，写法刻意区分——前者讲座位环的 14–18 in 与身后 36 in 通道（数字块），后者讲选址与防火规则（定性块）。", ""]

sec = "\n".join(L)
if "## §36.89" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
