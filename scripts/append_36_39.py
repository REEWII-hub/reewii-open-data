# -*- coding: utf-8 -*-
"""Append §36.39 (collection-card price/discount parity) to ledger + master list."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.39 集合页折扣与商品页（PDP）同步收口（2026-12-20 下午）

### 一、问题与结论

用户给了两张对照截图：PDP（3 Pieces Coffee Table Set）显示 `$72.49` + 划线 `$102.94` + `-30%`；某集合页同一件商品只显示单色 `$139.19`，其余三张卡也只有裸价，无划线价、无 `-X%`、无 FREE SHIPPING。

结论：**标准集合页/搜索页的商品卡本来就和 PDP 同步**（价格、划线价、折扣角标、免运角标俱全），真正不同步的是 2 个用裸 `{{ product.price | money }}` 手写价格的**自定义区块**，已修复。截图里的 `$139.19` 与现行价格体系冲突（该商品现价 72.49 / 划线 102.94，全库精确标题仅 1 条，不存在 139.19 的第二条上架），且该页同时缺 2026-10-26 之后才上线的角标，判断为 **12-14 调价前的旧缓存页面**。

### 二、取证范围

| 层面 | 方法 | 结果 |
|---|---|---|
| 价格数据 | Admin API：`variants{price compareAtPrice}`、`priceRangeV2`、`compareAtPriceRange` | compareAtPrice 102.94 正常存在，无硬编码价格 tag/metafield |
| 主题代码 | 385 个 liquid 全文扫描「有 money 无 compare_at」 | 22 个命中，其中面向购物者价格面的只有 2 个（见下） |
| 样式 | 42 个 CSS 资产扫描 `.compare-at-price/.rw-ship/.rw-badges` 的 `display:none/visibility:hidden` | 0 命中，排除「CSS 藏掉划线价」 |
| 全局设置 | `config/settings_data.json` | `show_sale_label=true`、角标色 `#ffe34f`、折扣价色 `#c33727` |
| 变体一致性 | 10,000 个 active 商品逐规格比对 | 单规格 5,349、多规格 4,651；多规格**全部**规格都有折扣，**0 个**「部分规格打折」（不存在"PDP 有、卡片无"的变体型缺口） |

> 注：Liquid 的 `product.compare_at_price` 等于**各规格划线价的最低值**（官方文档语义，等同 `compare_at_price_min`），不是"规格间不一致即为 null"。此前的一个假设不成立，未据此改任何代码。

### 三、线上实测（Chrome，真浏览器，逐卡 dump DOM）

| 页面 | 商品卡 | 划线价 | 折扣角标 | FREE SHIPPING |
|---|---|---|---|---|
| `/collections/traditional-bookcases` | 8 | 8/8 | 8/8 | 8/8 |
| `/collections/coffee-tables` | 30 | 30/30 | 30/30 | 30/30 |
| `/collections/storage-shed` | 30 | 30/30 | 30/30 | 30/30 |
| `/search?q=rattan+coffee+table` | 25 | 25/25 | 25/25 | 25/25 |

即：走 `snippets/product-card.liquid` → `snippets/price.liquid` 的标准卡片没有缺陷。

### 四、修复的 2 个区块（主题 192958988582，均 PUT 200）

| 资产 | 原写法 | 改为 |
|---|---|---|
| `sections/fall-product-row.liquid` | `<span class="fprow__price">{{ prod.price | money }}</span>` | 现价 + `<s class="fprow__was">{{ prod.compare_at_price | money }}</s>` + `<span class="fprow__off">-X%</span>`（`compare_at_price \\| minus: price \\| times: 100 \\| divided_by: compare_at_price \\| round`），并补两条样式与 `RW-PRICE-DISCOUNT` 幂等注释 |
| `sections/room-collection-hub.liquid` | 两处 `<span class="rw-price">{{ product.price | money }}</span>` | 现价 + `<s class="rw-compare">`（复用已有 line-through 样式）+ `<span class="rw-off">-X%</span>`，补 `.rw-off` 样式 |

- 备份：`dist\\fall-product-row.liquid.bak`、`dist\\room-collection-hub.liquid.bak`；改后快照 `*.liquid.now`；脚本 `scripts\\patch_price_discount_sections.py`（幂等 + 备份 + PUT 后读响应体）。
- `fall-product-row` 当前无模板引用（引用的是 `fall-product-row-auto`，它走 `fall-product-card`，本来就带 compare_at）；`room-collection-hub` 由 `collection.room-hub.json` 引用。

### 五、验收

用 `?view=room-hub` 直接渲染修正后的区块实测：`.rw-price` 24 个、`.rw-compare` 24 个、`.rw-off` 24 个，首卡文本 `$79.74  $98.44  -18%`——**24/24 全部同步显示折后价、划线价与折扣百分比**，无 Liquid 报错、样式未破坏原布局。

### 六、本轮未做

- 首页 header 735 KB（512 个菜单节点、80 个内联 SVG）未减，图标 sprite 化属主题级改造，需单独排期。
- 若用户能给出截图那张集合页的具体 URL，可再复核是否仍无折扣（当前判断为旧缓存页）。
"""

MASTER_SEC = """
### 0.13 集合页折扣与 PDP 同步收口（2026-12-20 下午）

- 全集取证：价格数据（API）、385 个 liquid、42 个 CSS、10,000 个 active 商品的规格划线价一致性 → 标准集合页/搜索页卡片本来就带「划线价 + -X% + FREE SHIPPING」，实测 4 个面 100% 命中。
- 真正不同步的 2 个手写裸价自定义区块已修（PUT 200）：`sections/fall-product-row.liquid`、`sections/room-collection-hub.liquid`；后者实测 24/24 张卡同时输出折后价、划线价、折扣百分比。
- 多规格商品无「部分规格打折」情形（0/4,651），不存在变体型折扣丢失。
- 截图中的 `$139.19` 与现行 72.49/102.94 冲突，判断为 12-14 调价前的旧缓存页面。
"""


def append(path, sec, marker):
    txt = io.open(path, encoding="utf-8").read()
    if marker in txt:
        print(os.path.basename(path), "already has", marker)
        return
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(txt + sec)
    print(os.path.basename(path), "->", os.path.getsize(path), "bytes")


append(LEDGER, LEDGER_SEC, "## 36.39")
append(MASTER, MASTER_SEC, "### 0.13 集合页折扣")
