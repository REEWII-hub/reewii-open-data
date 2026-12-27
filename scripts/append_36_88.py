# -*- coding: utf-8 -*-
"""追加 §36.88：答案块 batch 45–46（20 块），覆盖率 421 -> 441。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

R45 = [
 ("outdoor-sets", 106, "dining-table-room.csv (12)", "/pages/dining-table-sizes", 40),
 ("kids-duvet-cover-sets", 106, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 48),
 ("outdoor-tables", 105, "dining-table-room.csv (12)", "/pages/dining-table-sizes", 41),
 ("desks-worksurfaces", 105, "desk-chair-clearance.csv (8)", "/pages/desk-chair-clearance", 42),
 ("sofa-beds", 104, "sofa-seat-room.csv (10)", "/pages/sofa-seat-room", 44),
 ("island-and-billiard-lights", 104, "lighting-placement.csv (12)", "/pages/lighting-placement", 42),
 ("end-and-side-tables-round", 104, "coffee-table-room.csv (10)", "/pages/coffee-table-room", 41),
 ("figurines", 109, "定性（无表）", "—", 41),
 ("pastry-tools-beaters", 107, "定性（无表）", "—", 43),
 ("other-travel-and-luggage", 104, "定性（无表）", "—", 40),
]
R46 = [
 ("bed-blankets", 105, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 46),
 ("pendants-drops-finials", 103, "lighting-placement.csv (12)", "/pages/lighting-placement", 44),
 ("side-tables", 102, "sofa-seat-room.csv (10)", "/pages/sofa-seat-room", 48),
 ("lighted-exit-signs", 99, "lighting-placement.csv (12)", "/pages/lighting-placement", 42),
 ("dining-and-kitchen-kitchen-pantry", 101, "kitchen-island-aisle.csv (10)", "/pages/kitchen-island-aisle", 45),
 ("deck-boxes-and-yard-storage", 107, "定性（无表）", "—", 43),
 ("food-preparation-beverage-appliances", 105, "定性（无表）", "—", 45),
 ("spinners", 99, "定性（无表）", "—", 42),
 ("candleholders-and-lanterns-warmer", 103, "定性（无表）", "—", 42),
 ("christmas-garlands", 97, "定性（无表）", "—", 43),
]

L = ["", "## §36.88 答案块 batch 45–46（20 块）：覆盖率 421 → 441 / 1,008（43.8%）", "",
     "两批各 10 块全写、`userErrors: []`、线上 5/5 + 5/5 PASS；重扫 `collections 1008 | with answer_block 441`，无块集合 577。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for h, c, tb, pg, w in R45:
    L.append("| 45 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
for h, c, tb, pg, w in R46:
    L.append("| 46 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
L += ["",
      "**这两批解决的问题是「同一张表不能写出第二篇一样的话」**：`dining-table-room` 两次分别讲每座 24 in 与圆桌 36→108 / 60→132；`sofa-seat-room` 两次分别讲沙发床展开前后都留 36 in、边几离扶手 6 in 且前留 36 in；`lighting-placement` 三次分别讲吊灯离桌面 30 in / 岛台 30–36 / 层高每英尺加 3 in、出口指示灯 66–72 in 且离门套 6–12 in、吊坠 30/30–36 与层高补偿。", "",
      "**新引入的三张表**：`desk-chair-clearance`（书桌 24/30 in 深、42 in 拉椅、36 in 身后通道、102 in 房间下限）、`kitchen-island-aisle`（工作 42 / 通行 36 / 座位 48）、`coffee-table-room`（座高 18、顶面差 4 in、间隙 18 in、后走道 24 in）。mattress-sizes 第五、六次使用分别取「blanket 按床垫宽度 38/54/60/76」与「kids twin 38×75 + 42×78 含边框 + 侧 30 in」。", "",
      "**卡点记录**：`food-preparation-beverage-appliances` 首版正文 38 词被自检拦下（阈值 40），补一句「Check the tallest carafe against the tap before checkout.」到 45 词才放行——自检确实在起作用，不是摆设。", "",
      "**排除项不变**：`big-sale` / `on-sale-now` / `sale` / `new-in` / `other` / `w5281-product` 六个活动与垃圾句柄永久不做。", ""]

sec = "\n".join(L)
if "## §36.88" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
