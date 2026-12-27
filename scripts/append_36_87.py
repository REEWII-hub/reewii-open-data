# -*- coding: utf-8 -*-
"""追加 §36.87：答案块 batch 44（10 块），覆盖率 411 -> 421。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ROWS = [
 ("sheets", 116, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 45),
 ("benches-stools", 114, "bar-stool-height.csv (13)", "/pages/bar-stool-height", 47),
 ("ottomans-and-poufs", 113, "furniture-clearances.csv (23)", "/pages/furniture-clearances", 43),
 ("path-and-post-lights", 112, "lighting-placement.csv (12)", "/pages/lighting-placement", 42),
 ("seat-cushions-and-chair-pads-chair", 111, "sofa-seat-room.csv (10)", "/pages/sofa-seat-room", 46),
 ("photobooth-props-backdrop", 116, "定性（无表）", "—", 48),
 ("gazebos-and-canopies", 113, "定性（无表）", "—", 40),
 ("bbq-grills-outdoor-cooking-supplies", 112, "定性（无表）", "—", 45),
 ("ceiling-fans", 110, "定性（无表）", "—", 47),
 ("sheds-and-outdoor-storage", 109, "定性（无表）", "—", 45),
]

L = ["", "## §36.87 答案块 batch 44（10 块）：覆盖率 411 → 421 / 1,008（41.8%）", "",
     "5 数字 + 5 定性，`userErrors: []`，线上 5/5 + 5/5 PASS，重扫 `collections 1008 | with answer_block 421`。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for h, c, tb, pg, w in ROWS:
    L.append("| 44 | %s | %d | %s | %s | %d |" % (h, c, tb, pg, w))
L += ["",
      "**本批的取舍**：`sheets` 用 twin XL 38×80 对 twin 38×75 的 5 in 差（同一张表不再讲 queen 通用尺寸）；`ottomans-and-poufs` 借 `furniture-clearances` 的 R03「沙发前沿到茶几 14–18 in」把「当茶几用的脚凳」落到数字上；`seat-cushions-and-chair-pads-chair` 取 `sofa-seat-room` 的座深 34–38 / 前走道 36 / 两端 6。`ceiling-fans` 与 `gazebos-and-canopies` 数据集确实没有对应表（25 表里没有风扇与遮棚尺寸），按定性块口径写明「无数据行」，不自造数值。", "",
      "**排除项**：`big-sale`(5440)、`on-sale-now`(5439)、`sale`(5223)、`new-in`(421)、`other`(252)、`w5281-product`(177) 属活动页与垃圾句柄，永久不做答案块，否则会占用元字段配额又对 GEO 无价值。", ""]

sec = "\n".join(L)
if "## §36.87" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
