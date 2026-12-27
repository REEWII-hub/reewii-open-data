# -*- coding: utf-8 -*-
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
LP = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
txt = io.open(LP, encoding="utf-8").read()
if "<!-- §36.83 -->" in txt:
    print("already")
    raise SystemExit
body = r"""

<!-- §36.83 -->

## §36.83 AEO 基线补齐 + 答案块第四、五批：覆盖 78 → 91 / 1,008

**一、AEO 基线表补写 Grok 41–50（此前唯一未完成项，已闭环）**

- 卡因：`lark-cli sheets` 对 canvas token `ECb9OeumQFs5RMLoIZM022LHXDE` 连续 504；同时 `+workbook-create` 成功 → 故障限于**该 canvas 底层产物通道**，不是表格 API。
- 处置：生成完整副本（42 行）→ `+workbook-import` 导入飞书（`WjcRslCNZhUYl1tERpicI5nxnoh`，`extra: []` 无丢失，回读 `A1:L43`）；用户关闭画布后按规范写回原文件。
- 结果：`reewii-aeo-baseline-log.csv` 32 → **42 行 / 16,335 B**，备份 `*.bak-2026-12-20`。引擎分布：chatgpt 10 / gemini 11 / perplexity 10 / grok 10 / copilot 1。
- 口径保留：十行的 `answered_number` 仍是观测原话「24 tables / 275 rows」，不改成 25/287 —— 基线记录的是模型当时说了什么。

**二、覆盖率真值（1,008 集合全扫）**

| 时点 | 带 `custom.answer_block` | 被引用数据表 |
| --- | --- | --- |
| 本批前 | 78 | 25 / 25（此前判断"8 张表未被引用"已过期） |
| 本批后 | **91** | 25 / 25 |

**三、第四批（batch 8，8 个集合 / GA4 AI 落地流量排序，全部数字可逐格对回 CSV）**

| handle | 商品数 | 依据表（行数） | 数据页 |
| --- | --- | --- | --- |
| furniture | 10,856 | furniture-clearances (23) | /pages/furniture-clearance-dimensions |
| sofa-tables | 131 | coffee-table-room (10) | /pages/coffee-table-sizes |
| console-and-sofa-tables | 119 | coffee-table-room (10) | /pages/coffee-table-sizes |
| shoe-cabinets | 159 | closet-aisle (15) | /pages/closet-aisle |
| bedding-and-textiles-bedding-and-blankets | 1,253 | mattress-sizes (9) | /pages/mattress-sizes |
| home-bar-furniture | 356 | bar-stool-height (13) | /pages/bar-stool-height |
| dining-and-kitchen | 2,946 | dining-table-room (12) | /pages/dining-table-sizes |
| armchairs-ottomans | 179 | coffee-table-room (10) | /pages/coffee-table-sizes |

- 词数 42–55，全部落在 40–60 区间；`userErrors: []`，写 16 个 metafield。
- 同一张表服务多个集合时换行换句（L 形沙发用 100/120 in 长边，公寓沙发用 66/84 in），不做同文复制。

**四、第五批（batch 9，5 个集合，三个高流量照明集合入列）**

| handle | 商品数 | 依据表（行数） | 数据页 |
| --- | --- | --- | --- |
| security-and-flood-lights-spotlight | 37 | lighting-placement (12) | /pages/lighting-placement |
| picture-and-display-lights | 66 | lighting-placement (12) | /pages/lighting-placement |
| wall-lamps-sconces | 385 | lighting-placement (12) | /pages/lighting-placement |
| dining-and-kitchen-buffets-sideboards-and-bar | 967 | sideboard-depth (8) | /pages/sideboard-depth |
| sofas-by-material | 548 | sofa-seat-room (10) | /pages/sofa-sizes |

- 照明块分别取 L10（洗墙 18–24 出、36–48 间距）、L12（0.5774 × 落差）、L03/L05（60–66；镜侧 64–70、28–36 间距），互不复用句式。
- `userErrors: []`，写 10 个 metafield。

**五、线上逐页核验（13/13 全绿）**

- 第四批 8/8：`block=True note=True`（`furniture` 页面 4.7 MB）。
- 第五批 5/5：`block=True note=True`。
- **新踩坑**：走 `127.0.0.1:7890` 抓 storefront HTML 返回 **429**（出口 IP 被限流）；直连反而 200。数据抓 `products.json`/页面正文时先直连，失败再挂代理。

**六、脚本与产物**

- `scripts/write_answer_blocks_batch8.py`、`write_answer_blocks_batch9.py`（inspect/apply 双模式；词数、handle、数据页三重自检，行数从 CSV 实数取，不硬编码）。
- `scripts/verify_answer_blocks_batch8.py`、`verify_answer_blocks_batch9.py`（探针句 + `v2.4.0` + concept DOI 三重判定）。
- `scripts/scan_answer_block_state.py` → `dist/answer_block_state_2026-12-20.json`（全量快照，含每块字符数与 note）。
- `scripts/merge_grok_41_50.py`（生成副本）、`scripts/apply_grok_41_50_local.py`（带备份写回）。

**七、下一轮开工点**

- 覆盖率 91 / 1,008（9.0%）。下一批继续按 AI 落地流量往下取：`storage-benches`、`all-mirrors`、`floor-table-lamps`、`table-lamps` 等在表里没有对应行，需先判断是补表还是写定性块（现行规则：没表不写数）。
- 12-22 品牌实体 47 题复测是本轮 GEO 关键观测点，明天先做。
- Harvard Dataverse 副本仍 24 表 / 275 行 / v2.2.0，待刷新。
"""
txt = txt + body
io.open(LP, "w", encoding="utf-8").write(txt)
print("ledger %d -> %d" % (len(txt) - len(body), len(txt)))
