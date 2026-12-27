# -*- coding: utf-8 -*-
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARKER = "<!-- §36.76 -->"

BLOCK = MARKER + """

## §36.76 集合答案块第三批（7 个）：覆盖率 37 → 54

第二批（§36.75）之后继续按「有已发布表可引」推进，本轮再补 7 个，`with_answer_block` 从 47 升到 **54 / 1,008**。

| 集合 | 库存 | 取材表（行数） | 块内数字 | 数据页 |
| --- | --- | --- | --- | --- |
| bathroom-vanities | 1,107 | bathroom-vanity-clearance（10） | 48 双盆在 6×9 浴留 54（扣 32 门扇，ADA 需 48）；4×6 粉间 36 盆仅留 27 | /pages/bathroom-vanity-clearance |
| wardrobes | 1,073 | wardrobe-closet-depth（12） | 推拉门 24 深占 26 进深；30 铰链门占 54，步入式内仅剩 6 走道 | /pages/closet-depth-sizes |
| bedroom-furniture | 9,567 | bedroom-circulation（15） | Queen 双侧 36 需 132×116；10×10 房差 12；24 次级走道可容；King 差 4 | /pages/bedroom-circulation |
| bookcases | 185 | bookshelf-depth（10） | 标准书柜内深 10，6.5 精装只用 7.5；前置 36 走道 / 转身 42，房深 46 | /pages/bookshelf-depth-sizes |
| console-tables | 135 | sideboard-depth（8） | 玄关台 36×14，前 36 操作 + 36 走道 → 墙幅 86；餐边柜 60×16 | /pages/sideboard-depth |
| mirrors | 175 | wall-art-height（10） | 60 边柜上方中心 52（顶面 +7）；84 沙发上方 55；空墙用博物馆 57 | /pages/wall-art-hanging-height |
| curtains | 30 | curtain-rod-length（9） | 60 窗配 72 杆（每侧 +6）、72 宽帘；堆叠 22，杆高 64，顶余 32 | /pages/curtain-rod-length |

- 词数实测 40–49，全部落在 40–60 契约内；`metafieldsSet` 写 14 条，`userErrors: []`
- 线上验证 7/7：`/collections/<handle>` 200，块文本与 note 的 concept DOI 均命中
- 盘点复跑：`collections: 1008 with_answer_block: 54`（`reewii-collection-answerblock-inventory.csv` 已覆盖）

**表格侧**：`reewii-aeo-baseline-log.csv` 本节内再试 `+table-put` 一次，仍 `504 server time out`（`no sheets were written`）。已连续多轮，判断为该 Canvas 会话的后端通道故障，非参数问题；Grok 十行仍待写。

"""

with io.open(LEDGER, "r", encoding="utf-8") as f:
    before = f.read()
if MARKER in before:
    print("SKIP")
else:
    with io.open(LEDGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with io.open(LEDGER, "r", encoding="utf-8") as f:
        after = f.read()
    print("OK before=%d after=%d" % (len(before), len(after)))
