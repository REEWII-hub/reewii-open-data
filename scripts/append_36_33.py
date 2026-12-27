# -*- coding: utf-8 -*-
"""Append section 36.33 (collection consolidation) to the ledger and 0.8 to the master list."""
import io, os, sys

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

SEC = u"""
---

## 36.33 集合目录消重与重建（2026-12-19，已上线）

拍板清单前 3 项已全部执行完毕。所有删改前先建 301、再动资源，因此没有任何一个旧 URL 落到 404；模板引用在 handle 消失之前就已改指向。

### 一、合并：5 组「同一批货挂两个入口」

| 删除 | 保留 | 依据 | 301 |
|---|---|---|---|
| `seasonal-decor`（746 件） | `holiday-gifts`（746 件） | 两者皆 MANUAL、商品完全相同；保留那条被 `templates/collection.christmas.json` 按钮块引用的 | `/collections/seasonal-decor` → `/collections/holiday-gifts` |
| `seasonal-and-holiday-holiday-decor`（216） | `seasonal-and-holiday-d-cor`（216） | 两条 SMART 规则完全一致（tag `seasonal_holiday_decor`） | → `/collections/seasonal-and-holiday-d-cor` |
| `storage-shoe-storage`（190） | `shoe-racks-and-cabinets`（190） | 同上（tag `storage_shoe_shoe`） | → `/collections/shoe-racks-and-cabinets` |
| `japandi-home-office-desks`（128） | `traditional-home-office-furniture`（128） | 商品完全相同；后者在 `shop-by-style` 菜单 depth 1 | → `/collections/traditional-home-office-furniture` |
| `garment-racks`（99） | `clothes-racks`（99） | 95% 重叠；后者在 `shop-by-room` → Bedroom 下 | → `/collections/clothes-racks` |

合计消掉 5 条重复 URL、1,379 件重复挂载。保留页标题同时做了 ASCII 化：`Seasonal & Holiday Décor` → `Seasonal and Holiday Decor`。

### 二、改名：内容与 handle 不符的两条

| 旧 | 新 | 新标题 | 301 |
|---|---|---|---|
| `paper-towels`（51 件，实为垃圾袋+纸品+清洁剂） | `cleaning-supplies` | Cleaning Supplies & Paper Goods | 已建 |
| `fall-wall-mantel`（60 件，实为干花/永生花） | `dried-flowers` | Dried Flowers & Preserved Stems | 已建 |

改名后两个页面原本是空正文，同批补了正文与 5 条 FAQ（见下表），否则等于把 111 件商品搬到一个白页上。

### 三、删除并导向：内容与命名彻底不符的一条

`holiday-for-kids`（SMART，tag `hc-gift-kids`，64 件）实际是猫爬架、96" 云朵转角沙发、37" ottoman、10.6 gal 垃圾桶、壁灯、塔罗牌袋、电热毯、铸铝庭院家具的大杂烩，站内已有 `kids-furniture`（175 件，在 main-menu 的 Kids 下）承接同一意图。删除并 301 到 `/collections/kids-furniture`，无菜单/模板引用，零断链。

### 四、模板引用同步（先改引用，再让 handle 消失）

| 文件 | 原指向 | 改为 |
|---|---|---|
| `templates/page.inspiration-home-office.json` | `/collections/japandi-home-office-desks` | `/collections/japandi-home-office-furniture`（15 件，菜单存在） |
| `templates/collection.fall-decor.json` | `shopify://collections/fall-wall-mantel` | `shopify://collections/fall-dried-plants`（49 件） |
| `sections/fall-space-tiles.liquid` | `/collections/fall-wall-mantel` | `/collections/fall-dried-plants` |

三处写入均 REST 200，实时回读确认旧串 0 次、新串 1 次。注意：模板 JSON 里斜杠被转义成 `\\/`，纯字符串替换必须同时匹配转义形，否则会出现「200 但没改」。

### 五、`new-year-2027` 重建：29 件秋季货换成 12 件跨年货

原 29 件与 `thanksgiving-decor` 完全相同（南瓜、枫叶灯串、秋色桌旗、稻草人门挂），却挂在 `holidays-1` 菜单顶层叫 New Year 2027。已清空并换入：

| 用途 | 商品 |
|---|---|
| 拼年份 | 40" 蓝色数字 2 气球、40" 数字 0、40" 数字 7（Light Gold/Black） |
| 气球主体 | 122pcs 乳胶气球（含 Metallic Gold）、12" 彩色 confetti 气球、星形 spike 铝膜气球 |
| 支撑 | Balloon Sticks 35 支 |
| 氛围灯 | 300 LED 暖白灯串（3000K，带自动定时） |
| 烛光 | 9 件套无焰蜡烛、100 只装电池茶蜡、带遥控的细长无焰蜡烛 |
| 摆件 | 木质烛台灯笼（MDF+玻璃） |

配了新正文（1,003 字符，讲清 2027 要买两个 2、一个 0、一个 7，以及乳胶/铝膜寿命差）与 6 条 FAQ。**页面现在只有 12 件商品** —— 这是站内真实库存的诚实结果：全站 `title:"new year"` 命中 0、`noisemaker` 命中 0，没有 "Happy New Year" 横幅可挂。

### 六、同批补齐的正文与 FAQ（3 个页面）

| handle | 正文 | FAQ | 回读 |
|---|---|---|---|
| `cleaning-supplies` | 133 词（垃圾袋尺寸 4/13/30 gal 与桶匹配、纸张数 vs 卷数） | 5 条 | 759 字符 / 5 条 |
| `dried-flowers` | 134 词（pampas 掉絮用发胶定型、避直射光） | 5 条 | 786 字符 / 5 条 |
| `fall-dried-plants` | 119 词（花器高≈花束 2/3、远离暖气） | 5 条 | 686 字符 / 5 条 |
| `new-year-2027` | 1,003 字符 | 6 条 | 1,463 字节 / 6 条 |

### 七、验收结果

- 10 个保留/新建 handle 全部回读：标题、商品数、正文长度、SEO 标题齐备（`holiday-gifts` 746、`kids-furniture` 175、`new-year-2027` 12、`cleaning-supplies` 51、`dried-flowers` 60、`fall-dried-plants` 49 等）。
- 8 个旧 handle 全部 `collectionByHandle` 返回 null。
- 全站 redirect 总数 10,859 条，8 条新 301 逐条命中，目标与预期一致。
- 店面 `/collections/*` 对非浏览器 HEAD 一律 429（既有行为），故跳转仅以 Admin API 为准，浏览器访问正常。

### 八、遗留与下一轮

1. `new-year-2027` 只有 12 件，若补货出现数字气球 1/9、烟花棒、香槟杯道具、倒计时牌，应优先加进来。
2. `japandi-home-office-desks` 与 `traditional-home-office-furniture` 的 128 件商品本身既不 japandi 也不 traditional（电竞桌、写字桌、升降桌），本轮只解决命名冲突，风格归属未纠正；`shop-by-style` 下其余 12 个风格集合是否同类问题尚未逐一核。
3. `fall-wall-mantel` 改成 `dried-flowers` 后，与 `fall-dried-plants`（49 件）在语义上有重叠，是否再合并待定。
4. 89 个空描述集合里大头仍是秋季系列（`fall-decor` 262、`shop-fall-decor` 262、`fall-decor-under-20` 148、`fall-decor-20-50` 101）。
5. 首页 2.64 MB / 740 条内链 / 239 个去重集合（`promotional_collections_yuKzog` 476 KB）—— 第 4 项待拍板事项，未动。
"""

SEC2 = u"""
### 0.8 集合目录消重与重建（2026-12-19 已上线）

- **合并 5 组重复入口**：`seasonal-decor`→`holiday-gifts`、`seasonal-and-holiday-holiday-decor`→`seasonal-and-holiday-d-cor`、`storage-shoe-storage`→`shoe-racks-and-cabinets`、`japandi-home-office-desks`→`traditional-home-office-furniture`、`garment-racks`→`clothes-racks`。全部「先建 301 再删」，无 404。
- **改名 2 条**：`paper-towels`→`cleaning-supplies`（Cleaning Supplies & Paper Goods）、`fall-wall-mantel`→`dried-flowers`（Dried Flowers & Preserved Stems），均带 301 并补正文＋5 FAQ。
- **删除 1 条**：`holiday-for-kids`（64 件杂货）→ 301 到 `kids-furniture`（175 件，菜单在 Kids 下）。
- **模板 3 处引用改指向**：inspiration 办公桌 tile → `japandi-home-office-furniture`；fall-decor 与 fall-space-tiles 的 Wall & Mantel tile → `fall-dried-plants`。
- **`new-year-2027` 重建**：清掉 29 件感恩节货，换入 12 件真正跨年货（数字 2/0/7 气球、122pcs 金色乳胶、confetti、星形铝膜、气球杆、300 LED 暖白灯串、无焰蜡烛三款、木质灯笼），配 1,003 字符正文＋6 FAQ。
- **验收**：Admin API 回读 10 个保留 handle 齐备、8 个旧 handle 全 null、10,859 条 redirect 中 8 条新 301 命中。店面 `/collections/*` 对非浏览器请求 429，跳转以 Admin API 为准。
- **待定**：`new-year-2027` 仅 12 件偏薄；风格集合的商品归属未纠正；`dried-flowers` 与 `fall-dried-plants` 语义重叠；秋季系列 4 个集合（共 773 件挂载）仍空描述；首页体重问题未动。
"""


def append(path, text):
    with io.open(path, "a", encoding="utf-8") as f:
        f.write(text)
    print("%s now %d bytes" % (os.path.basename(path), os.path.getsize(path)))


if __name__ == "__main__":
    for p, t in ((LEDGER, SEC), (MASTER, SEC2)):
        if os.path.exists(p) and t[:80] in io.open(p, encoding="utf-8").read():
            print("%s already has this section, skipped" % os.path.basename(p))
            continue
        append(p, t)
