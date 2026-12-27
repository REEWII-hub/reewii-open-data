# -*- coding: utf-8 -*-
"""Append the batch-2 addendum to both docs (idempotent)."""
import io

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = ROOT + r"\REEWII-外链台账-2026-12-17.md"
MASTER = ROOT + r"\SEO-GEO-网站与外链资产总清单-2026-12-18.md"


def append(path, marker, block):
    s = io.open(path, encoding="utf-8").read()
    if marker in s:
        print("skip:", marker); return
    io.open(path, "w", encoding="utf-8").write(s.rstrip() + "\n\n" + block.strip() + "\n")
    print("appended:", marker)


append(LEDGER, "SEC-36-41-B2", r"""
### 五、第二批正文（同夜续做，13 个集合）

<!-- SEC-36-41-B2 -->

同一手法再写 13 篇，写入后逐篇读回比对首句（13/13 一致，480-560 字符）：

`rolling-pins-baking-tools` 95 词、`party-banners` 80、`christmas-candleholders` 97、
`cookie-cutters-stamps` 86、`christmas-tree-toppers` 85、`snow-globes` 95、`christmas-wreaths` 91、
`gift-wrap-storage` 90、`holiday-light-storage` 88、`fall-throw-pillow-covers` 88、`artificial-trees` 94、
`christmas-ball-ornaments` 94、`photobooth-props` 84。

脚本 `scripts\write_thin_collection_copy2.py`（写入 + 读回比对二合一），计划 `dist\thin_collection_copy_plan2.json`。

**累计：集合正文 27 篇（14 + 13），空描述集合从 131 降到 104。**

仍刻意不写的 3 个（内容与标题不符）：`christmas-garlands`（混入秋季/仿真绿植）、
`ornament-storage`（混入礼品篮与缝纫套装）、`fall-tablescape-dining`（50 件全是 LED 电子蜡烛，无桌面布艺）。
→ 这类集合要么改标题、要么改选品，写文案只会放大错误。
""")

append(MASTER, "SEC-0-15-B2", r"""
<!-- SEC-0-15-B2 -->

- 集合正文第二批 13 篇上线（读回 13/13 一致）。**累计 27 篇手写正文，空描述集合 131 -> 104。**
- 剩余 104 个中，抽样显示多数类型归属干净、可继续按规定写（每篇必须先取该集合真实在售商品）；
  已确认不宜自动写的：`leather-sofas`、`velvet-sofas`、`balloons`、`farmhouse-dining-room-furniture`、
  `farmhouse-kitchen-furniture`、`christmas-garlands`、`ornament-storage`、`fall-tablescape-dining`。
""")
