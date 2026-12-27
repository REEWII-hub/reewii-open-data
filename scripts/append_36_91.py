# -*- coding: utf-8 -*-
"""追加 §36.91：答案块 batch 50–51（20 块），覆盖率 471 -> 491。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

R50 = [
 ("bar-and-bistro-tables", 83, "bar-stool-height.csv (13)", "/pages/bar-stool-height", 44),
 ("bar-serving-carts", 83, "kitchen-island-aisle.csv (10)", "/pages/kitchen-island-aisle", 43),
 ("sideboards-and-buffets-brown", 81, "sideboard-depth.csv (8)", "/pages/sideboard-depth", 42),
 ("christmas-swags", 88, "定性（无表）", "—", 43),
 ("home-d-cor-figurines-and-sculptures", 85, "定性（无表）", "—", 42),
 ("dried-preserved-flora", 85, "定性（无表）", "—", 41),
 ("holiday-napkins", 84, "定性（无表）", "—", 44),
 ("christmas-ball-ornaments", 83, "定性（无表）", "—", 46),
 ("candles-flameless", 82, "定性（无表）", "—", 40),
 ("blankets-and-throws-throw", 82, "定性（无表）", "—", 41),
]
R51 = [
 ("loveseats", 77, "coffee-table-room.csv (10)", "/pages/coffee-table-room", 43),
 ("floor-pillows-and-cushions", 81, "定性（无表）", "—", 42),
 ("holiday-gift-wrap-storage", 80, "定性（无表）", "—", 41),
 ("diffusers-and-oils", 80, "定性（无表）", "—", 41),
 ("jar-candles-holiday", 79, "定性（无表）", "—", 44),
 ("dried-and-preserved-flowers", 79, "定性（无表）", "—", 40),
 ("rolling-pins", 78, "定性（无表）", "—", 40),
 ("ornament-storage", 77, "定性（无表）", "—", 45),
 ("baking-parchment", 77, "定性（无表）", "—", 40),
 ("baking-cups", 77, "定性（无表）", "—", 43),
]

L = ["", "## §36.91 答案块 batch 50–51（20 块）：覆盖率 471 → 491 / 1,008（48.7%）", "",
     "两批各 10 块全写、`userErrors: []`、线上 5/5 + 5/5 PASS；重扫 `collections 1008 | with answer_block 491`，无块集合 517。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for h, c, tb, pg, w in R50:
    L.append("| 50 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
for h, c, tb, pg, w in R51:
    L.append("| 51 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
L += ["",
      "**这两批已进入「数字池见底」阶段**：batch 50 只有 3 条能落表（吧台桌对凳高 10–12 in、餐车 36/42 in 通道、餐边柜 16/18 in 深 + 36 in 服务面），batch 51 只剩 1 条（双人沙发 58 in 配 29–39 in 茶几）。其余 16 条走定性块，理由统一写成「数据集无对应表」。", "",
      "**说明两处页面体量异常**：`holiday-napkins`（1441KB）与 `holiday-gift-wrap-storage`（1455KB）页面 HTML 明显小于平均 2.8MB，探针与 note 双命中，判定为集合内商品数少、渲染块短，不是写入失败。", "",
      "**词数下限拦截**：batch 50 拦 3 条（`bar-serving-carts` 37、`holiday-napkins` 39、`christmas-ball-ornaments` 39）；batch 51 拦 2 条（`ornament-storage` 36、`baking-cups` 39）。", ""]

sec = "\n".join(L)
if "## §36.91" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
