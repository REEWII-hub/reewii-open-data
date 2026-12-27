# -*- coding: utf-8 -*-
"""Append this round's record (style taxonomy cleanup) to the two ReeWii docs."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.35 风格矩阵治理：先量化，再只动能证明的（2026-12-19 深夜）

### 一、先做减法：把"重复"这件事量化到数字

- 全站 **1,015 个集合**，商品数分布：0 件 0 个、1–9 件 **55 个**、10–19 件 170、20–49 件 258、50+ 件 532。
- 风格类集合 **208 个**，按风格前缀 × 房间枚举后，涉及商品 **4,305 个商品-集合关系**。
- **关键事实：全站没有任何 `style:*` 标签**。590 件风格集合商品里，带 `style:*` 的为 0 件；风格集合全部是**手工挂载、无规则**（`ruleSet` 为空）。也就是说风格归属没有任何数据基础，只有人工判断。
- 同一房间被 2 个以上风格同时收录的商品-房间对：**401 组**；其中 39 件商品同时在 2 个风格集合、1 件在 3 个。
- 用标题 + 品类 + 现有标签做风格词打分（boho: rattan/cane/wicker…，japandi: oak/weathered…）：能无歧义判定的只有 **79 组**，**22 组**双方打平，**300 组**标题里根本不含风格词（典型 Amazon 式标题 "Nightstand with 2 Drawers"）。结论：靠关键词自动重分风格不可行，这一层不能硬做。
- 商品集**完全相同**（按 product-id 集合比对）的集合有 **7 组 14 个**：
  glam-apartment-furniture == glam-home-furniture；glam-storage-cabinets == traditional-cabinets；
  glam-bookcases == traditional-bookcases；rustic-chairs == traditional-chair；
  japandi-bathroom-cabinet == japandi-bathroom-furniture；glam-dining-room-furniture == traditional-dining-room-furniture；
  traditional-bedroom-bench == traditional-bedroom-furniture。
- 房间集合与自家 hub 的重合度：glam-apartment 1.00、glam 0.92、japandi-outdoor-bench 0.91、japandi-bathroom-* 0.87、rustic-end-tables 0.74、shabby-chic-bedroom 0.56…

### 二、这轮实际动了的（都可逆，且都先建 301）

1. **同风格别名合并 3 组**（别名侧菜单引用为 0）：glam-apartment-furniture → glam-home-furniture、japandi-bathroom-cabinet → japandi-bathroom-furniture、traditional-bedroom-bench → traditional-bedroom-furniture，各建 301 后删除。
2. **风格根集合合并 4 组**（名称同名、商品数只有 5–9，而 hub 有 48–134）：japandi → japandi-home-furniture、boho-furniture → boho-home-furniture、contemporary → contemporary-home-furniture、mid-century-modern → mid-century-modern-home-furniture，各建 301 后删除。这 4 个都是"点进去只有 5 件货"的落地页，属于最伤转化的一类。
3. **修正风格页卡片链接**：`sections/page-style-hub.liquid` 里 12 个风格卡的链接直接写死了上面 4 个别名集合（`/collections/japandi|` 这类管道分隔配置串）。已全部改指 -home-furniture hub（4 处），PUT 200，回读 0 处残留。Shopify 资产读回有缓存，PUT 后立刻 GET 会拿到旧长度，需隔几秒复核。
4. **薄集合 noindex 框架**：`layout/theme.liquid` 增加可逆钩子——`collection.metafields.custom.seo_noindex == true` 时输出 `<meta name="robots" content="noindex,follow">`；随后给 **25 个**薄集合（<10 件且不在任何菜单里）打了该 metafield。撤掉 metafield 即恢复索引，不需要改代码。

### 三、刻意没动的（有理由）

- **跨风格同商品集的 4 组**（glam-storage-cabinets == traditional-cabinets、glam-bookcases == traditional-bookcases、rustic-chairs == traditional-chair、glam-dining == traditional-dining）：其中 glam-dining 与 traditional-dining **都在 shop-by-style 菜单里**，合并会破坏菜单；其余三组谁对谁错没有数据依据（无风格标签、标题无风格词），301 到另一边在语义上是错的。这四组留待人工看货后再定。
- 26 个薄集合但**在菜单里**（如 bed-guardrails 3 件）：不动索引，否则菜单指向不可索引页更难解释。

### 四、验收

- 3+4 条 301 全部浏览器实测落地正确（japandi-bathroom-cabinet、japandi 均跳转到对应 hub，无 404）。
- 风格卡片链接：资产回读 0 处别名残留。
- noindex：theme.liquid 回读钩子存在（21,174 B），kitchen-knives 的 `custom.seo_noindex` = true，两个 hub 无该 metafield。
- **未完成验收**：`<meta name="robots">` 是否真的输出到 HTML 需要浏览器看源码，当时 CU 进入 `CU_PAUSED` 状态（用户接管），按约定不绕过，留待下一轮用无痕窗口 `view-source:` 复核。

### 五、首页体重（未动，已定位）

- `templates/index.json` 只有 21 个区块、69 条集合引用（27 个唯一），**不是首页链接膨胀的主因**。
- 链接主要来自菜单：全站菜单节点 **364 个**（main-menu 68、shop-by-style **127**、shop-by-room 40、shop-by-need 27…），菜单里引用的集合 **249 个**；首页另有 5 个 collection 类型的促销块会展开商品。
- 图片懒加载：大区块本身不含裸 `<img>`，都走 snippet，且已有 `loading: lazy` 逻辑；2.64 MB 的体量更像是"瓦片 + 商品卡数量"造成的，不是缺懒加载。要真正瘦身需要减瓦片/减每块商品行数，属视觉改动，留待确认。
"""

MASTER_SEC = """
### 0.10 风格矩阵治理（2026-12-19 深夜）

- **量化结论**：全站 1,015 个集合，55 个不足 10 件，208 个风格集合涉及 4,305 条商品-集合关系；**全站 0 个 `style:*` 标签**，风格集合 100% 手工挂载、无规则 → 风格归属没有数据基础，关键词只能判定 79/401 组，不能机器重排。
- **已合并 7 个集合（均先 301）**：glam-apartment-furniture、japandi-bathroom-cabinet、traditional-bedroom-bench（同风格别名）+ japandi、boho-furniture、contemporary、mid-century-modern（5–9 件的根别名 → 48–134 件的 hub）。
- **风格卡链接修正**：`sections/page-style-hub.liquid` 里 4 处卡片原本指向 5 件货的别名集合，已改指 hub。
- **薄集合 noindex 机制**：theme.liquid 新增 `custom.seo_noindex` 钩子（可逆），已标记 25 个 <10 件且不在菜单的集合；菜单里的 26 个薄集合不动。
- **保留待人工**：4 组跨风格同商品集（glam/traditional 的 storage-cabinets、bookcases、chair、dining），其中 dining 两侧都在菜单里。
- **首页体重**：index.json 仅 69 条集合引用，链接膨胀来自菜单 364 节点 / 249 个集合；图片已有懒加载。瘦身需减瓦片或减商品行，属视觉改动，待确认。
- **待复核**：meta robots 的实际输出（CU_PAUSED 未绕过）。
"""


def append(path, sec, marker):
    txt = io.open(path, encoding="utf-8").read()
    if marker in txt:
        print(os.path.basename(path), "already has", marker)
        return
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(txt + sec)
    print(os.path.basename(path), "appended", len(sec), "chars ->", os.path.getsize(path))


append(LEDGER, LEDGER_SEC, "## 36.35")
append(MASTER, MASTER_SEC, "### 0.10 风格矩阵治理")
