# -*- coding: utf-8 -*-
"""Append tonight's section to the two living docs (idempotent by marker)."""
import io

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = ROOT + r"\REEWII-外链台账-2026-12-17.md"
MASTER = ROOT + r"\SEO-GEO-网站与外链资产总清单-2026-12-18.md"


def append(path, marker, block):
    s = io.open(path, encoding="utf-8").read()
    if marker in s:
        print("skip (exists):", marker)
        return
    if not s.endswith("\n"):
        s += "\n"
    io.open(path, "w", encoding="utf-8").write(s + "\n" + block.strip() + "\n")
    print("appended:", marker, "->", path, "new size", len(s + block))


LEDGER_BLOCK = """
## §36.41 集合层元数据补齐（2026-12-19 夜间自主批次）

<!-- SEC-36-41 -->

### 一、做法与判据

`audit_meta_coverage.py` 全量扫描：1,008 个集合里空/过短描述 131 个、缺 SEO title 73 个、缺 SEO description 74 个；
10,000 个 active 商品里缺 alt 仅 23 条媒体（2 个商品）。商品元数据基本干净，缺口全在集合层。

写正文前先否决了模板化批量生成（`fill_collection_desc.py` 草案）：类型拼接重复、大小写被破坏、商品名截断出病句、
句式与品类串味。**131 个集合不一起写**，改为「只给内容真实的集合手写，错配的先不动」。

### 二、已上线（均 API 写入并读回复核）

| 项 | 数量 | 接口 | 回执 |
|---|---|---|---|
| 集合 SEO title+description | 73 | GraphQL `collectionUpdate` | ok 73 / err 0 |
| `bedroom-furniture` SEO | 1 | GraphQL `metafieldsSet`（global.title_tag / description_tag） | userErrors [] |
| 集合正文（手写，80-107 词） | 14 | GraphQL `collectionUpdate` | 14/14 读回 >480 字符 |
| 商品图片 altText | 6（2 个商品各 3 图） | `productUpdateMedia` | 2/2 |

SEO 文案口径：title = `{Collection Title} | ReeWii`（>60 字符截断）；description = `Shop {n} {Title} at ReeWii, including {first product short name}. Free US shipping and easy returns.`（>158 字符退化）。

`bedroom-furniture`（9,567 件）是**新式集合**：`collectionUpdate` 报 `The collection uses features that are incompatible with the legacy collection API`，REST `smart_collections/{id}.json` 返回 404。
**绕过方式**：Shopify 的集合 SEO 实际存在 `global.title_tag` / `global.description_tag` 两个 metafield 上，直接 `metafieldsSet` 写这两个键，`collection.seo` 立即回读为新值。
→ 以后遇到同一报错，不要再试 REST，直接走 metafield。**这是本次最有复用价值的发现。**

正文写入的 14 个集合：`fabric-sofas`、`faux-leather-sofa`、`sofa-slipcovers`、`bar-serving-carts`、
`bar-cabinets`、`wine-cabinets`、`jar-candles`、`christmas-stockings`、`christmas-tree-skirts`、
`artificial-plants`、`diffusers`、`candlestick-holders`、`holiday`、`party-supplies`。
每篇都先取该集合真实在售商品（标题、类型、价格区间）再写，不提价格、不做"best seller"类无据宣称。

### 三、审计发现（需要在后台做决策，不动手）

1. **集合内容错配（会直接伤转化）**
   - `leather-sofas`（56 件）里绝大多数是 **Leather Look 沙发套**（Sofa/Loveseat/Recliner Slipcovers），真皮沙发只有两三款；
   - `velvet-sofas`（43 件）里主要是 **拉出床/沙发床** 与天鹅绒沙发套；
   - `balloons`（970 件）抽样 24 件里 **18 件是 Party Packs**，气球本体 6 件；
   - `farmhouse-dining-room-furniture` / `farmhouse-kitchen-furniture` 都同时挂着 Bedroom Furniture Sets 与 Kitchen Islands。
   → 这四个（组）集合**故意没写正文**：写"皮革沙发"介绍等于描述页面上不存在的商品。正确顺序是先修选品归属，再补文案。

2. **集合内重复标题**：117 个待补集合里，每集合抽 24 件就有 37 条标题重复（`diffusers` 一个集合里 10 个商品同名同款不同价）。
   这既稀释站内链接权重，也让集合页 SERP 出现同质标题。

3. 剩余 117 个空描述集合，抽样看多数**类型归属是干净的**（`rolling-pins-baking-tools` 24/24 Rolling Pin、
   `christmas-wreaths` 24/24 Wreaths、`snow-globes` 24/24），可以继续按同一手法逐篇写，但必须逐集合取真实商品，不能套模板。

### 四、脚本

- `scripts\write_thin_collection_copy.py`（手写文案 + `--apply` 写入，幂等）
- `scripts\verify_copy_and_fix_seo.py`（读回校验 + metafield 绕过）
- `scripts\audit_remaining_thin.py`（剩余 117 个集合的类型分布与集合内重复标题）
- `scripts\audit_meta_coverage.py`、`backfill_seo_meta.py`、`sample_thin_collections.py`
- 数据：`dist\seo_backfill_plan.json`、`dist\thin_collection_copy_plan.json`、`dist\thin_collections_remaining.json`、`dist\thin_collection_samples.json`
"""

MASTER_BLOCK = """
## §0.15 集合元数据覆盖率（2026-12-19 夜间更新）

<!-- SEC-0-15 -->

- 集合总量 1,008。SEO title/description 覆盖：**74/74 已补**（`bedroom-furniture` 走 metafield 绕过，见台账 §36.41）。
- 集合正文：14 个手写上线（80-107 词）；剩余 **117 个仍为空**，清单见 `dist\thin_collections_remaining.json`（含每集合主类型分布）。
- 商品层：10,000 active 商品缺 alt 的 23 条媒体已清零到 0（2 个商品 6 图补齐）；缺 seo.title / seo.description 均为 0。
- 未做且不建议自动做的：`leather-sofas`、`velvet-sofas`、`balloons`、`farmhouse-*-furniture` —— 内容与集合主题错配，先修选品归属再写文案。
- 集合内重复标题：抽样 117×24 命中 37 条，待去重（同款不同价的老问题）。
"""

append(LEDGER, "SEC-36-41", LEDGER_BLOCK)
append(MASTER, "SEC-0-15", MASTER_BLOCK)
