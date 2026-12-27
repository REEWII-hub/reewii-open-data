# -*- coding: utf-8 -*-
"""追加 §36.86：答案块 batch 42–43（20 块），覆盖率 391 -> 411。"""
import io, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ROWS = [
 (42, "emergency-light-fixtures", 129, "lighting-placement.csv (12)", "/pages/lighting-placement", 52),
 (42, "tapestries", 127, "wall-art-height.csv (10)", "/pages/wall-art-height", 47),
 (42, "comforter-and-bedding-sets", 125, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 49),
 (42, "chair-pads", 127, "bar-stool-height.csv (13)", "/pages/bar-stool-height", 51),
 (42, "cookie-cutters-stamps", 129, "定性（无表）", "—", 43),
 (42, "decorative-wreath-storage", 126, "定性（无表）", "—", 46),
 (42, "balloons-foil", 126, "定性（无表）", "—", 42),
 (42, "outdoor-and-garden-fire-pits-and-grills", 125, "定性（无表）", "—", 48),
 (42, "holiday-decorations", 125, "定性（无表）", "—", 42),
 (42, "diffusers-and-oils-oil", 125, "定性（无表）", "—", 44),
 (43, "bedding-and-textiles-bed-sheets", 125, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 52),
 (43, "bed-sheets-2", 125, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 47),
 (43, "duvet-covers-and-down-comforters", 119, "mattress-sizes.csv (9)", "/pages/mattress-sizes", 49),
 (43, "alarm-clocks", 121, "nightstand-height.csv (9)", "/pages/nightstand-height", 45),
 (43, "string-and-led-strip-lights-christmas", 121, "lighting-placement.csv (12)", "/pages/lighting-placement", 47),
 (43, "security-and-flood-lights-emergency", 119, "lighting-placement.csv (12)", "/pages/lighting-placement", 43),
 (43, "bedroom-furniture-sets", 121, "bedroom-circulation.csv (15)", "/pages/bedroom-circulation", 48),
 (43, "bath-mats-and-rugs", 121, "bathroom-vanity-clearance.csv (10)", "/pages/bathroom-vanity-clearance", 44),
 (43, "photobooth-props-photobooth", 122, "定性（无表）", "—", 45),
 (43, "lamp-shades-and-sets", 115, "定性（无表）", "—", 49),
]

L = ["", "## §36.86 答案块 batch 42–43（20 块）：覆盖率 391 → 411 / 1,008（40.8%）", "",
     "同一条流水线跑到第 43 批，两批都是 10 块全写、`userErrors: []`、线上核验各 5/5 + 5/5 PASS。", "",
     "| 批次 | handle | 商品数 | 依据表（行数） | 数据页 | 词数 |", "| --- | --- | --- | --- | --- | --- |"]
for n, h, c, tb, pg, w in ROWS:
    L.append("| %d | %s | %d | %s | %s | %d |" % (n, h, c, tb, pg, w))
L += ["",
      "**两批的取材理由（避免同一张表被写成同一段话）**：`mattress-sizes` 被用了 5 次，但每次只取一个面——尺寸对照（queen 60×80 / full 54×75 / twin 38×75）、split king 两半 38×80 拼成 76×80、duvet 与 california king 72×84 的适配、64×83 含 2 in 边框的成品床；`lighting-placement` 三次分别取柜上 36–48 / 12–18 in 内缩、洗墙 36–48 / 18–24 in 离角、壁装 60–66 in 中心高；`chair-pads` 借 `bar-stool-height` 的 10–12 in 落座间隙讲「垫子把间隙推过 12 in 就太高」。", "",
      "**真值链路**：batch 42 后重扫 `collections 1008 | with answer_block 401`，batch 43 后 `411`；无块集合 607 → 597（按 1008 − 411 计）。", "",
      "**台账补写（本次一并完成）**：核对发现旧台账只写到 §36.83（停在 91/1,008），batch 10–41 的 32 批全部漏记，已用 `scripts/gen_ledger_36_84.py` 从各批脚本的 `BLOCKS` 字面量还原真实写入内容补齐 §36.84（32 批 / 313 块脚本口径、实际新增 300，含逐条 handle、商品数、依据表与词数），并把 Dataverse 的身份卡点单独写成 §36.85。生成器首跑报 `ValueError: not enough values to unpack (expected 4, got 2)`，原因是早批脚本的 `BLOCKS` 还是 2 元组（handle + 正文），按长度做兼容后重跑通过。", ""]

sec = "\n".join(L)
if "## §36.86" in io.open(LEDGER, encoding="utf-8").read():
    print("already present, abort")
    sys.exit(0)
with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as fh:
    fh.write(sec)
print("appended", len(sec), "chars")
