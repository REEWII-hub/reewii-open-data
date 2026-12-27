# -*- coding: utf-8 -*-
"""Idempotently append section 36.43 / 36.44 to the ledger doc."""
import io

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

BLOCK = r"""
---

## §36.43 集合 SEO 标题全站收敛（238 条压缩 + 166 条后缀统一 + 22 条重名区分）

**背景**：全站 1,008 个集合里 238 条 `seo.title` 超 60 字符（最长 80），格式多为
`主词 - 修饰词 - REEWII` / `主词, 关键词 & 关键词 | ReeWii`，属历史文案；另有 166 条用 `- ReeWii` 后缀，
11 组（22 个集合）两条标题完全同字。

### 一、压缩算法（`scripts\fix_long_titles.py`）

目标形态 `core + " | ReeWii"`，总长 ≤60，故 core 预算 **49 字符**。迭代四轮才收敛：

1. 按 ` - ` 取首段 → 过激（`Cabinets | ReeWii` 17 字符，关键词丢失），废弃。
2. 分段贪心 + 词去重 → 更糟（`Vanity | ReeWii` 12 字符），且 `parts[0][:BUDGET]` 后无条件 `rsplit(" ",1)`
   会切掉短串的最后一个词（自造 bug），废弃。
3. 保留关键词头部、`core[:49]` 后按词边界切，再 tidy：反复剥尾部弱词直到稳定。弱词表最终包含
   连词/介词（& and with for or the a an in of to on at by）、泛形容词（modern classic luxury premium
   large small heavy duty portable adjustable stackable multi electric waterproof privacy all-weather
   multifunctional vintage indoor outdoor executive ceramic cooling plush decorative unique lifelike
   ultralight compressible solar smart reversible sectional）、场景词（patio bistro accent wall home
   bedroom holiday dressing）、以及 rolling/folding/toddler/travel/tabletop。
4. 若切点后残留 `& Word`（读起来像被截断），整段丢掉；`é→e`；`360°` 直接移除（保证纯 ASCII）。
5. 与站内既有 ≤60 标题冲突时，从原串向后多取 1–5 个词（仅做轻清洗、**不再走弱词剥离**，否则
   `String Lights - Outdoor Patio` 会被剥回 `String Lights` 再次撞车），仍冲突才回退集合标题。

**预演结果**：238 条，长度 22–59（p10=41，中位 52），计划内重复 0，与站内既有标题冲突 0，非 ASCII 0。

**写入**：`metafieldsSet` 写 `global.title_tag`，238/238 无报错；逐条比对线上值 **238/238 一致**。

### 二、后缀统一（`scripts\normalise_title_suffix.py`）

166 条 `... - ReeWii` 改为 `... | ReeWii`。因后缀长 1 字符，先预演：166 条全部 ≤60（最长 60），
与既有标题冲突 0。写入 166/166，无报错。

### 三、重名标题区分（`scripts\fix_dup_titles.py`）

11 组重复各给不同标题，保留各自关键词、口径诚实（大盘页保留纯关键词，并行页用 "Shop ... by Style/Type"）：

| 集合对 | 采用标题 |
| --- | --- |
| bedroom / shop-bedroom | Bedroom Furniture & Decor ／ Shop Bedroom Furniture by Style & Type |
| living-room / shop-living-room | Living Room Furniture & Decor ／ Shop Living Room by Style & Seating Type |
| office / home-office | Home Office Furniture & Desks ／ Shop Home Office Furniture & Storage |
| dining-kitchen / dining-and-kitchen | Dining & Kitchen Furniture ／ Shop Dining & Kitchen Furniture & Decor |
| lighting / shop-lighting | Lighting & Lamps ／ Shop Lighting by Room & Fixture Type |
| storage / shop-storage | Storage Furniture & Organizers ／ Shop Storage & Organization by Type |
| gift-wrap-storage / holiday-gift-wrap-storage | Gift Wrap Storage & Organizers ／ Holiday Gift Wrap Storage |
| ornament-storage / holiday-ornament-storage | Ornament Storage Boxes & Cases ／ Holiday Ornament Storage |
| fall-tablescape / fall-tablescape-dining | Fall Tablescape Decor ／ Fall Dining Table Decor & Tablescapes |
| fall-kitchen / fall-kitchen-textiles | Fall Kitchen Decor & Textiles ／ Fall Dish Towels & Kitchen Linens |
| ice-cream-machines / ice-cream-machines-1 | Ice Cream Makers & Frozen Dessert Machines ／ Ice Cream Machines & Soft Serve Makers |

写入 22/22。**终态（`scripts\verify_titles.py` + `audit_titles_and_thin.py` 双重复核）**：
1,008 个集合 **0 条超 60、0 组重名、后缀统一 1,008/1,008 为 `| ReeWii`**。

回滚依据：`dist\title_rewrite_plan.json`（238 条 old/new）、`dist\suffix_normalise_plan.json`（166 条）、
`dist\dup_title_fix_plan.json`（22 条），均含原值。

---

## §36.44 集合正文第三轮（23 篇）与集合结构复核

### 一、本批正文（全部写入后读回逐字符比对一致）

批次 5（`scripts\write_thin_collection_copy5.py`，11 篇，92–100 词）：
`new-in`、`kitchen-fixtures`、`baking-mats-pans`、`small-kitchen-appliances`、`drinkware-glassware`、
`candle-lamps`、`holiday-for-organizers`、`holiday-for-host`、`holiday-for-her`、`holiday-for-him`、`party-packs`。

批次 6（`scripts\write_thin_collection_copy6.py`，12 篇，83–93 词）：
`rustic-` / `modern-` / `industrial-dining-room-furniture`、`farmhouse-bedroom-` / `farmhouse-living-room-` /
`farmhouse-dining-` / `farmhouse-home-furniture`、`contemporary-bedroom-` / `contemporary-home-furniture`、
`mid-century-modern-bedroom-` / `mid-century-modern-dining-` / `mid-century-modern-home-furniture`。

累计集合正文 **88 篇**（14+13+9+29+11+12）。每篇先取该集合真实在售商品的标题/类型/价格区间再写，
不写价格、不做无据宣称，结尾给一条可执行的测量或安装提醒。

### 二、结构复核（新增证据）

- **48 件风格 × 房型集合不是共用同一批商品**：17 个这类集合两两比对，product id 集合**各不相同**，
  与 `rustic-dining-room-furniture` 的重叠为 0–7/48。此前"风格标签没在维护"的怀疑不成立，问题只是没写正文。
- **确认两对重复集合**（同一批商品两个页面）：
  `farmhouse-kitchen-furniture` ⊂ `farmhouse-dining-room-furniture`（41/48，按标题 38/45）；
  `contemporary-kitchen-furniture` = `contemporary-dining-room-furniture`（47/48，按标题 39/40）。
  这两对只给 dining 一侧写了正文，kitchen 一侧**故意留空**，等合并或改选品后再动。
- **选品与集合名不符、故意不写正文**（写了等于放大错误）：
  `contemporary-living-room-furniture` 42/48 是 Lighting Fixtures；
  `contemporary-dining-room-furniture` 与 `contemporary-kitchen-furniture` 42/48 是 Bedroom Furniture Sets；
  `mid-century-modern-living-room-furniture` 20/48 是 Dressers；
  `kitchen` 19/48 是 Meat Grinders（其余为榨汁机/温度计/量杯等小工具）。
- **仍需上游决策的重复集合**（本轮未动，不自行删除）：`fall-gifts`=`fall-gift-basket`、
  `fall-kitchen-textiles`=`fall-dish-cloths-dish-towels`、上述两对 kitchen/dining，
  以及 6 组 `shop-*` 与主集合（bedroom/living-room/office/dining-kitchen/lighting/storage）——
  后 6 组已在标题层做了意图区分，但页面内容仍是同一批商品。

### 三、当前存量

仍无可用正文（strip html 后 <60 字符）**56 个**，清单 `dist\collections_still_thin.json`；
其中约 30 个属"选品错配/重复对"，需要先改选品规则或合并，而不是继续写。
"""

if "§36.43 集合 SEO 标题全站收敛" in io.open(DOC, encoding="utf-8").read():
    print("already appended, skip")
else:
    with io.open(DOC, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    s = io.open(DOC, encoding="utf-8").read()
    bad = [c for c in s if ord(c) < 32 and c not in "\n\r\t"]
    print("appended. chars:", len(s), "| control chars:", len(bad))
