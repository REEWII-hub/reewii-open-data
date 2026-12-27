# -*- coding: utf-8 -*-
"""Append batch-3 record to both docs (idempotent, raw strings only)."""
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


append(LEDGER, "SEC-36-41-B3", r"""
### 六、第三批正文（9 个集合）+ 渲染链路核验

<!-- SEC-36-41-B3 -->

第三批：`headwear` 100 词、`backgrounds` 89、`pastry-tools-beaters` 87、`pendants-drops-finials` 88、
`bells-sleigh-bells` 85、`figurine-ornaments` 90、`kettles-tea-machines` 87、`christmas-swags` 96、
`appliance-mixers-grinders` 83。写入后逐篇读回比对首句，9/9 一致。
脚本 `scripts\write_thin_collection_copy3.py`，计划 `dist\thin_collection_copy_plan3.json`。

**累计 36 篇手写集合正文，空描述集合 131 -> 95。**

**渲染链路核验（重要，避免白写）**：`templates/collection.json` 的 section 顺序为
`media-with-text -> main-collection-banner -> collections-list -> related-collection -> product-grid -> recently-viewed -> collection-description`，
其中 `sections/collection-description.liquid` 在 `collection.description` 非空时渲染（带 `truncate-text` 折叠 + Read more），
`main-collection-banner` 也会输出一次描述；`snippets/rw-collection-schema.liquid` 取 `description | truncatewords: 45` 喂 JSON-LD。
→ 写入的描述会同时出现在页面正文与结构化数据里，GEO 侧也吃到这份文本。

第三批里仍排除的：`artificial-flowers`（170 件里混入亡灵节祭坛套装、门廊鹅服装）、`christmas-garlands`、
`ornament-storage`、`fall-tablescape-dining`。
""")

append(MASTER, "SEC-0-15-B3", r"""
<!-- SEC-0-15-B3 -->

- 集合正文第三批 9 篇上线（读回 9/9）。**累计 36 篇，空描述集合 131 -> 95。**
- 渲染链路已核验：默认集合模板含 `collection-description` 区块 + banner 描述 + `rw-collection-schema`（truncatewords 45 进 JSON-LD），写入即上线可见。
- 新增不宜自动写集合：`artificial-flowers`（混入节庆祭坛/服装道具）。
- 剩余 95 个：多为节庆小件与厨房小工具，可按同一流程继续；每篇必须先取真实在售商品再写。
""")
