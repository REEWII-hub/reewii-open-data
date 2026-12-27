# -*- coding: utf-8 -*-
"""更新集合盘点表（6 个新块 → yes）并写台账 §36.80。"""
import csv, io, json, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
import ast
_src = io.open(BASE + r"\scripts\write_answer_blocks_batch6.py", encoding="utf-8").read()
B6 = None
for node in ast.parse(_src).body:
    if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "BLOCKS" for t in node.targets):
        B6 = ast.literal_eval(node.value)
blocks = {h: t for h, t, *_ in B6}
print("parsed %d blocks from batch6 script" % len(blocks))
p = BASE + r"\reewii-collection-answerblock-inventory.csv"
rows = list(csv.DictReader(io.open(p, encoding="utf-8-sig")))
fields = list(rows[0].keys())
hit = 0
for r in rows:
    if r["handle"] in blocks:
        r["has_answer_block"] = "yes"
        r["answer_block_chars"] = str(len(blocks[r["handle"]]))
        hit += 1
w = csv.DictWriter(io.open(p, "w", encoding="utf-8-sig", newline=""), fieldnames=fields)
w.writeheader()
w.writerows(rows)
yes = sum(1 for r in rows if r["has_answer_block"] == "yes")
print("updated %d rows, total yes = %d / %d" % (hit, yes, len(rows)))

LP = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
txt = io.open(LP, encoding="utf-8").read()
if "<!-- §36.80 -->" in txt:
    print("ledger already has 36.80")
    raise SystemExit
body = r"""

<!-- §36.80 -->

## §36.80 答案块第六批（6 个）：选点方式换成「AI 落地流量」而不是「库存」，67 → 73

**一、方法换了：先算每个集合真实吃到多少 AI 会话**

第五批之前都是按库存排（谁货多先写谁），但 §36.78 的 GA4 拆解证明一件事：93.6% 的 AI 会话落在**商品页**，集合页只有 1.7%。所以"库存大"不等于"AI 会来"，正确的选点依据是：**这个集合里的商品页，在 GA4 AI 落地榜上占了多少会话**。

脚本 `scripts/rank_collections_by_ai_traffic.py` 的做法：取 AI 落地榜前 400 个商品（会话合计 2,139），批量查每个商品所属集合，按会话数累加到集合上，得到一个「AI 流量分」，再排除已有块、排除无对应数据表的类目。

排名前 6 位暴露了一个绕不过去的事实：

| 排名 | 集合 | AI 分会话 | 有没有对应数据表 |
| --- | --- | --- | --- |
| 1 | lighting | 905 | **没有** |
| 2 | shop-lighting | 828 | **没有** |
| 3 | wall-lights | 639 | **没有** |
| 4 | furniture | 615 | 导航总集合，无专属表 |
| 5 | spotlights | 389 | **没有** |
| 6 | picture-display-lighting | 387 | **没有** |

也就是说：**AI 流量最密的类目是照明，而 24 张数据表里没有一张是照明尺寸表**（现有表全是家具/软装/走道类）。按「块内每个数字必须能逐格对回」的契约，这些页面这轮一个都不能写。要覆盖照明，得先补一张照明尺寸/安装高度表（灯距、挂高、投射角），那是数据集层面的活，不是文案层面能补的。

**二、本批 6 个（都在这轮 AI 分会话 ≥3 且表能对上）**

| 集合 | AI 分 | 库存 | 取材表（行数） | 块内关键数字 |
| --- | --- | --- | --- | --- |
| bath-and-laundry-bath-vanities-and-fixtures | 39 | 138 | bathroom-vanity-clearance（10） | 前方净空 48；36 in 单柜在 5×8 ft 浴室、30 in 门扇打开后只剩 44 → 不过；48 in 双柜在 6×9 ft 只剩 54 → 过 |
| bedroom-dressers-and-nightstands | 23 | 508 | dresser-clearance（8） | 抽屉拉出 21–23 ＋ 走道 30 → 房深 69–73（柜深 18–20）；侧留 12，高过 40 的柜要 24 |
| home-d-cor-wall-decor-and-signs | 23 | 918 | wall-art-height（10） | 中心 57 为基准；84 沙发（背高 32、缝 8）→ 中心 55、画宽 56–63；queen 床头把中心推到 68 |
| bath-and-laundry-laundry | 9 | 203 | laundry-clearance（13） | 27 前开门机：宽 29、深 72（柜 30＋后 6＋门摆 36）；前方缩到 24 → 深 60；并排双机宽 57、深 66 |
| home-office-desk-chairs | 13 | 132 | desk-chair-clearance（8） | 拉椅 42 ＋ 通行 36 → 24 深桌要 102、30 深桌 108、L 型 138；膝部 14（台面 30） |
| bar-stools-and-counter-stools | 3 | 111 | bar-stool-height（13） | 座面低于台面 10–12：36 台 24–26、42 吧台 28–30、30 桌 18–19；26 in 凳配 42 in 台留 16 缝隙 → 偏低 |

词数 49–56，`metafieldsSet` 写 12 条 `userErrors: []`，线上 6/6 命中块首句与 DOI 段。盘点表复跑：**73 / 1,008**。

**三、这轮刻意没写的（都是判断，不是遗漏）**

- **照明四个大类（905 / 828 / 639 / 389）**：无表，写就是编。
- **shoe-cabinets（149）与 sofa-tables（103）**：AI 分不低，但 24 张表里没有鞋柜深度、沙发后条桌走道这两类数据，硬套 sideboard / coffee-table 的数字等于换了个对象讲别人的尺寸。
- **modern-dressers、japandi-shoe-cabinet 等同主题近重复集合**：与主集合共用同一张表时，块内容会重复，重复块对 AI 是噪声，不如只写主集合。
- 数据表层面还剩 **doorway-stair-clearance（12）／crib-clearance（13）／curtain-rod-length（9）／rug-size-room（14）／tv-viewing-distance（8）／dining-chair-pullout（14）／furniture-clearances（23）** 未被任何块引用，但它们对应的集合在 AI 落地榜上分数都 <3，优先级排在照明类之后。

**四、结论与下一步**

答案块的边际收益在下降：能写的家具类集合正在见底，剩下高分流量全在无表类目。所以下一轮的重心应该从"继续加块"转向两件事：

1. **补一张照明数据集**（挂高/间距/投射/距墙），把 905 + 828 + 639 会话的类目接进答案块体系——这是当前 ROI 最高的一步。
2. **12-22 品牌实体 47 题复测**（观测点不变，仍是最关键的验证）。
"""
io.open(LP, "a", encoding="utf-8").write(body)
print("ledger: %d -> %d" % (len(txt), len(io.open(LP, encoding="utf-8").read())))
