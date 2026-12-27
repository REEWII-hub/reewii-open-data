# -*- coding: utf-8 -*-
"""追加 §36.90：答案块 batch 49（10 块），覆盖率 461 -> 471。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ROWS = [
 ("storage-cabinets-and-lockers-wall", 89, "closet-aisle.csv (15)", "/pages/closet-aisle", 40),
 ("bed-pillows", 88, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 47),
 ("island-lights", 87, "lighting-placement.csv (12)", "/pages/lighting-placement", 47),
 ("figurine-lamps", 85, "lighting-placement.csv (12)", "/pages/lighting-placement", 44),
 ("modern-end-table", 84, "coffee-table-room.csv (10)", "/pages/coffee-table-room", 44),
 ("outdoor-storage", 90, "定性（无表）", "—", 42),
 ("seat-floor-cushions", 88, "定性（无表）", "—", 44),
 ("christmas-wreaths", 87, "定性（无表）", "—", 46),
 ("dining-and-kitchen-tabletop-and-kitchenware", 86, "定性（无表）", "—", 40),
 ("security-and-flood-lights", 85, "定性（无表）", "—", 40),
]

L = ["", "## §36.90 答案块 batch 49（10 块）：覆盖率 461 → 471 / 1,008（46.7%）", "",
     "5 数字 + 5 定性，`userErrors: []`，线上 5/5 + 5/5 PASS，重扫 `collections 1008 | with answer_block 471`，无块集合 537。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for h, c, tb, pg, w in ROWS:
    L.append("| 49 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
L += ["",
      "**这一批的分流判断**：数据集 25 张表已被前 48 批覆盖得差不多，剩下的高流量句柄里能戏到数字的只有五个（墙柜通道、枕头对床垫宽度、岛台灯中心距、塑像灯壁位、现代边几间隙），其余五个确实无表可依，按定性块口径写明 `no dataset row`。**不再为了凑数字硬套表**，这是本批的取舍原则。", "",
      "**避重处理**：`island-lights` 只讲 26–30 in 中心距与「按岛长数灯」（batch 45 的 `island-and-billiard-lights` 讲的是离台面 30–36 + 离端 12 in）；`storage-cabinets-and-lockers-wall` 只讲 24 + 36 = 60 的单面通道（batch 47 讲的是两排对开 42 in）；`modern-end-table` 只讲离座 18 / 后走道 24 / 顶面差 4（batch 45 的 `end-and-side-tables-round` 讲的是圆几与沙发扶手高度）。", "",
      "**词数下限再拦 4 条**：`bed-pillows` 39、`island-lights` 36、`seat-floor-cushions` 38、`christmas-wreaths` 39，逐条补句到 44–47 词才放行。", ""]

sec = "\n".join(L)
if "## §36.90" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
