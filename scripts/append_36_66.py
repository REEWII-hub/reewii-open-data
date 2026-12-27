# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.66 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.66 集合页答案块补到 17 个（线上核验 17/17）

在 §36.65 的 11 个基础上再补 6 个，全部数字取自已发布数据表，`metafieldsSet` userErrors 全空，线上逐页核验 `rw-aba__a` + `rw-aba__n` 同时存在。

| 新增集合 | 词数 | 依据表 | 关键数字 |
|---|---|---|---|
| office | 44 | desk-chair-clearance（8 行） | 书桌 48×24×30 in，椅后 42 in，再加 36 in 通道 → 102 in 进深 |
| bedside-tables | 46 | nightstand-height（9 行） | 女王床垫面 30 in → 床头柜 28–32 in 高、22 in 宽、16 in 深，24 in 取物半径 |
| sideboards | 44 | sideboard-depth（8 行） | 六人餐桌配 60×16×34 in，前 36 in 备餐 + 36 in 通道 → 88 in 墙面 |
| kitchen | 49 | kitchen-island-aisle（10 行） | 单人 42 in / 双人 48 in 岛台通道，24 in 岛深 → 108 in；带吧椅 122 in |
| bath-laundry | 45 | laundry-clearance（13 行） | 前开门洗衣机 27×30 in，两侧 1 + 后 6 → 29 in 宽，门前 36 in → 72 in 进深 |
| baby-nursery | 48 | crib-clearance（13 行） | 婴儿床贴墙或离墙 ≥10 in（2–9 in 是夹困风险），28×52 in + 36 in 通道 → 64×88 in |

**覆盖率现状**：17 / 全站 310 个集合。剩下 293 个里，绝大多数是风格/场景聚合页（`boho-*`、`modern-*` 等 14×3 组）与无数据表的品类（outdoor、lighting、mirrors、clocks、cushions、seasonal decor），**没有对应数据表的一律不写**，避免为了覆盖率编数字。

**口径统一**：所有 17 条共用同一句式 note（单位 / 行数 / v2.2.0 / concept DOI / 表页 URL / 核对日期），模型从任意一条都能反查到同一份数据集。

**脚本**：`write_answer_blocks_pilot.py`（5）、`write_answer_blocks_batch2.py`（6）、`write_answer_blocks_batch3.py`（6）、`verify_answer_blocks_17.py`。
"""

io.open(P, "a", encoding="utf-8").write(BLOCK)
print("appended", len(BLOCK))
