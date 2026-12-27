# -*- coding: utf-8 -*-
"""Append §36.40 (style hub live pricing) to ledger + master list."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.40 真正的原因锁定：Shop by Style 14 个风格页在用手写死价格（2026-12-20 下午）

### 一、用户第二张截图指向的页面查明了

用户两次截图都是同一页：`https://reewii.com/pages/style-boho`（Shop by Style → Boho 风格页），卡片列表正好是「18" Boho Pouf / 27" Rattan Bar Stools / Console Table with Rattan Drawers / Narrow Side Table / 5-Tier Bookshelf / Coffee Bar Cabinet / Caramel Walnut Nightstands / Boho Storage Bench / 3 Pieces Coffee Table Set / 58 inch Futon / Rattan Storage Basket / 14inch Pouf」这 12 件，价格 $139.19 / $307.71 / $68.86 / $81.19 与截图完全一致。

根因：`sections/page-style-hub.liquid` 用一个 `{% capture %}` 数据表（字段 `handle~title~price~img`）**把价格写死成字符串**，卡片直接输出 `{{ pf[2] }}`：

```
<p class="rwst__pprice">{{ pf[2] }}</p>
```

所以价格既不随后台调价更新，也永远不可能出现划线价与折扣角标，与 PDP 天然不一致。全主题 808 个资产（541 个文本资产）全量扫描：`$xx.xx` 形式的硬编码金额**只出现在这一个文件**（其余命中都是 locales 里的示例文案与 SVG 路径），因此这是唯一一类「死价面」。

同时印证：`$139.19` 是这件咖啡桌套 12-14 调价**之前**的旧价（现价 72.49 / 划线 102.94），全库按标题只存在 1 条该商品，不是重复上架。

### 二、修法（主题 192958988582，PUT 200）

把卡片循环改成实时取数，静态行只作兜底：

- `{% assign lpr = all_products[pf[0]] %}` 按 handle 取实时商品；
- 标题用 `lpr.title`，主图用 `lpr.featured_image | image_url: width: 640`（原来用的是写死的 cdn 图址）；
- 价格：`{{ lpr.price | money }}` + `<s class="rwst__pwas">{{ lpr.compare_at_price | money }}</s>` + `<span class="rwst__poff">-X%</span>`，百分比用 `times: 100.0 | divided_by: compare_at_price | round`（**必须用浮点**，整数除法会把 29.58% 截成 29%，与 PDP 的 -30% 不一致）；
- 补 `.rwst__pwas` / `.rwst__poff` 两条样式（划线灰、红色圆角角标）；
- 商品取不到时（`lpr == blank`）才回落到静态价格，避免空白卡。

脚本：`scripts\\patch_style_hub_live_price.py`、`scripts\\patch_style_hub_round.py`（均幂等 + 备份 `dist\\page-style-hub.liquid.bak` + 改后快照 `.now`）。

### 三、验收

`/pages/style-boho` 实测：12 张卡 **12/12** 同时输出折后价、划线价、折扣百分比，图片懒加载到位（`naturalWidth=640`），布局无变化。逐卡对照 PDP：

| 商品 | 改前（死价） | 改后（实时） | PDP |
|---|---|---|---|
| 3 Pieces Coffee Table Set | $139.19 | **$72.49 / $102.94 / -30%** | $72.49 / $102.94 / -30% |
| 58 inch 3-in-1 Futon | $307.71 | $307.71 / $373.89 / -18% | 同 |
| Rattan Divided Storage Basket | $68.86 | $68.99 / $98.40 / -30% | 同 |
| 14inch Water Hyacinth Pouf | $81.19 | $84.09 / $108.25 / -22% | 同 |
| 5-Tier Bookshelf | $182.69 | $223.98 / $313.57 / -29% | 同 |
| Caramel Walnut Nightstands | $289.99 | $305.99 / $355.80 / -14% | 同 |

数据表里 14 个风格页共 160 个商品 handle 全部 **ACTIVE 且可解析（160/160，0 缺失）**，因此不存在死链，兜底分支实际不会触发；但从此调价、上架、下架都会自动同步。

### 四、同类面复核（本轮新增）

- `/pages/shop-by-need`：48 处价格文本全部成对出现（现价 + 划线价），无缺陷；该页划线用样式而非 `<s>` 标签，`s=0` 属正常，不能作为判据。
- 集合页 / 搜索页 / room-hub 的结论沿用 §36.39（分别 8/8、30/30、30/30、25/25、24/24 命中）。
"""

MASTER_SEC = """
### 0.14 Shop by Style 风格页死价改造（2026-12-20 下午）

- 用户截图页面查明为 `/pages/style-boho`：`sections/page-style-hub.liquid` 把 12 件商品价格写死在 `handle~title~price~img` 数据表里，故价格恒为旧值（咖啡桌套 $139.19，现价 $72.49）且永不显示划线价/折扣。
- 已改为 `all_products[handle]` 实时取数：标题、主图、现价、划线价、`-X%`（浮点除法避免 29% vs 30% 误差），静态行仅兜底；PUT 200。
- 验收 12/12 张卡与 PDP 完全一致（$72.49 / $102.94 / -30%）；14 个风格页共 160 个 handle 全部 ACTIVE、0 死链。
- 全主题 541 个文本资产扫描：`$xx.xx` 硬编码金额仅此一处，其余价格面（集合页/搜索页/room-hub/shop-by-need）均已验证同步。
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


append(LEDGER, LEDGER_SEC, "## 36.40")
append(MASTER, MASTER_SEC, "### 0.14 Shop by Style")
