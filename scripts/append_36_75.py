# -*- coding: utf-8 -*-
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARKER = "<!-- §36.75 -->"

BLOCK = MARKER + """

## §36.75 集合答案块第二批（10 个）+ 决策页互链 + 集合内链扩容

**一、答案块：37 → 47 个集合**

盘点基线：1,008 个集合里只有 37 个带 `custom.answer_block`（`scripts/inventory_answer_blocks.py`，产出 `reewii-collection-answerblock-inventory.csv`）。第二批按「有已发布数据表可引」为唯一准入条件，选了 10 个高库存集合，每个块的数字都能在 `dist/kaggle_stage/*.csv` 里逐格对回去：

| 集合 | 取材表（行数） | 块内数字 | 数据页 |
| --- | --- | --- | --- |
| dining-tables（950 品） | dining-table-room（12） | 60×36 座 6 需 132×108 房；48 圆桌 4~6 座需 120×120 | /pages/dining-table-sizes |
| dining-chairs（283） | dining-chair-pullout（14） | 30 无抽椅位、36 余 6、42 余 12、60 可过人 | /pages/dining-chair-pullout |
| sectionals（825） | sofa-seat-room（10） | L 型 120×90，需 132 墙 + 162 房深（含 24 几 + 30 走道） | /pages/sofa-sizes |
| bed-frames（1888） | mattress-sizes（9） | Queen 60×80 → 框 64×83，房间 124×119 | /pages/mattress-sizes |
| kitchen-islands-carts（380） | kitchen-island-aisle（10） | 单厨 42 / 双厨 48；带座位 12 台沿 + 44 座区 / 60 背后通行 | /pages/kitchen-island-aisle-width |
| bar-stools（114） | bar-stool-height（13） | 36 台配 24–26，42 台配 28–30；26 配 42 台余 16 即「儿童椅」 | /pages/bar-stool-height |
| tv-stands-and-media（73） | tv-viewing-distance（8） | 65 屏 56.7 宽，78/106 两档视距，房深 168，挂高 42 | /pages/tv-size-viewing-distance |
| rugs（46） | rug-size-room（14） | 84 沙发需 100×56；72×36 餐桌需 120×84 | /pages/rug-sizes |
| home-office-desks（167） | desk-chair-clearance（8） | 48×24 标准，抽椅 42 + 走道 36 → 房深 102；60×30 需 108 | /pages/desk-chair-clearance |
| apartment-sofas（70） | sofa-seat-room（10） | 74×34，需 86 墙 + 106 房深（含 24 几 + 18 间隙） | /pages/sofa-sizes |

写法严守既有契约：`custom.answer_block` 40–60 词纯文本（实测 44–52 词，无越界），`custom.answer_note` 一行 `Inches unless stated…Source: ReeWii Open Data, <table> (<N> rows, v2.2.0, concept DOI 10.5281/zenodo.25243603), table page <page>; verified 2026-12-20.`。写入走 `metafieldsSet`，`userErrors: []`，20 条 metafield 全部落库。

**线上验证（10/10）**：`/collections/<handle>` 带 `?cb=` 复抓，200；正文里块文本与 note 的 concept DOI 均命中：dining-tables / dining-chairs / sectionals / bed-frames / kitchen-islands-carts / bar-stools / tv-stands-and-media / rugs / home-office-desks / apartment-sofas。重跑盘点确认 `with_answer_block: 47`。

**二、两个决策页互链（此前互为孤岛）**

`/pages/apartment-furniture-clearance-chart`（1,509 词）与 `/pages/ada-vs-design-guideline-clearance`（1,251 词）上线后互不相连，只有 `/pages/open-data` 一处入口。已各加一段正文内链：

- apartment chart 尾段 → `The ADA vs design guideline comparison lines them up, alongside the source for each number.`
- ADA 页尾段 → `For the same numbers applied room by room… see the apartment furniture clearance chart for studios, one-bed and two-bed layouts.`

走 `pageUpdate`，`userErrors: []`；改前正文备份 `dist/shopify-backup/page-<handle>-before-crosslink.html.bak`。复抓确认两页互链各命中 1 次，`/pages/open-data` 对两页也各命中 1 次。

**三、集合正文内链扩容（10 个集合各加一条）**

此前只从 sofas / beds / bedroom 三个集合链到新页。本轮补：sectionals、dining-tables、bed-frames、kitchen-islands-carts、apartment-sofas、tv-stands-and-media、dining-chairs 七个 → apartment chart；home-office-desks、bar-stools 两个 → ADA 对比页；rugs → `/pages/rug-size-for-living-room`。每处一段 `<p>`，描述长度 879–1,007 → 1,034–1,214 字符，`collectionUpdate` 全部 `userErrors: []`；`/collections/sectionals` 复抓确认锚文本已渲染。改前描述存 `dist/collection_desc_before.json`。

**四、llms.txt 收录核对**

`/llms.txt`（20,904 字符）已同时收录两个决策页（`apartment-furniture-clearance-chart` 2 次、`ada-vs-design-guideline-clearance` 1 次），并含 24 张数据表的页面清单与逐表引用行。本轮 10 个答案块所引的数据页全部在列，无需改 llms.txt。

**五、仍未落表**

`reewii-aeo-baseline-log.csv`（token `ECb9OeumQFs5RMLoIZM022LHXDE`，sheet `0wdaXw`）本轮再试 `+table-put` 与 `+csv-get`，两者均 `504 server time out`（`+table-put` 回执明确 `no sheets were written`）。按 Canvas 规则未改盘上文件，Grok 41–50 十行仍以 `dist/grok_e_group_put.json` 待写；等 Canvas 会话恢复正常后再灌。

**下一步（优先级序）**

1. 表格恢复后灌 Grok 十行（`dist/grok_e_group_put.json`，append 到第 34 行起）。
2. 2026-12-22 重跑 47 题（Grok Expert，新会话），看品牌实体改造是否被模型读到。
3. 继续第三批答案块：剩 178 候选里还有 bookshelf / sideboard / nightstand / closet / dresser / crib / laundry / bathroom / doorway 等 9 张表未铺，对应集合按库存降序取 10–15 个。
4. 49/50 收录：站内入口已从 3 处扩到 14 处（open-data + 两页互链 + 10 个集合），下一步只能靠外站指向与时间。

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
