# -*- coding: utf-8 -*-
"""Append this round's record to the two ReeWii docs (idempotent)."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.34 集合页站内互链 + 秋季四集合落地 + "写了不渲染"的真因（2026-12-19 夜）

### 一、互链板块最终落在布局层，不再碰 collection 模板

新建 section + 写进 `templates/collection*.json` 的 order 这条路在本主题上不可靠，实测结论：

| 实验 | 结果 |
|---|---|
| 最小标记 section 插 `templates/collection.json` 的 order 第 0 位 | ✅ 立刻渲染 |
| 同一 section 放到 product-grid 之后 / 倒数第二 / 末尾 | ❌ 一律不输出 |
| 8 个单变量探针（纯 div / text 设置 / range 设置 / presets / 单行 liquid / 多行 liquid / `collection.handle` 插值 / 普通 assign）全放头部 | ✅ 8/8 渲染（说明 schema 形态与 liquid 写法都不是拦截点） |
| `?sections=` / `?section_id=` 取任意板块（含 product-grid） | ❌ 一律 null，不能当验收手段 |
| 模板 PUT 返回 422 | order 里残留已删除的 section key；先清理 order 再 PUT 即 200 |

因此互链改成 **snippet + 布局层挂载**：`snippets/rw-related-collections.liquid`，在 `layout/theme.liquid` 里紧随集合页 FAQ 的 render 之后插入带 `RW-GEO-RELATED` 标记的条件行。43 个 collection 模板里的探针块（`blk_*` / `rw_t*` / `probe_*`）已全部剔除，18 个探针 section 文件已 DELETE，模板回到干净结构。

### 二、互链逻辑（现行版本）

- `links` 用哨兵 `"|"` 起手、每项 append `handle + "|"`、`split: "|"`、输出时过滤空串 —— 修掉了"首个链接变成空标题自链接"的 bug。
- 配比：风格页 = 1 条同风格 hub + 最多 3 条同风格换房间（`all_products_count > 5`）+ 最多 4 条同房间换风格；家族页（fall / holiday）= 家族内互链，`count < 4` 才补核心类目。
- 风格识别用双数组：`style_keys`（mid-century 排在 modern 之前，避免被 `modern-` 抢先命中）与 `style_prefixes`（拼 handle 用，mid-century → `mid-century-modern`）；rooms 用 9 个 `*-furniture` token。

三页实测（无痕窗口，线上主题）：`boho-bedroom-furniture`、`beds`、`fall-decor` 均在 FAQ 之下、页脚之上出现 "Explore related collections" 卡片；`fall-decor` 输出 8 张（under-20 107、20-50 136、fall-living-room 18、fall-front-door 45、flameless 31、pillow covers 58、wreaths 21、dried plants 49）。

### 三、秋季集合：抽样后发现比"空描述"更严重的问题

- `fall-decor` 与 `shop-fall-decor` 规则完全相同（都是 `TAG EQUALS season:shop-fall-decor`），商品集 jaccard = **1.000**（各 262 件）。处理后：hero 按钮改指 `fall-decor-under-20` → `urlRedirectCreate` 建 `/collections/shop-fall-decor` → `/collections/fall-decor` → `collectionDelete` 删除 shop-fall-decor（683197923622），无 404。
- 两个价格带用标签规则（`rwfall-price:under20` / `20to50`）但标签本身失真：under-20 里 49/148 件 ≥ $20，20-50 里 8/101 件 < $20。试过改 `VARIANT_PRICE` 规则：Shopify 对变体价格是"任一变体命中即算"，20-50 直接膨胀到 222/262，**不可用**；且 `CollectionRuleRelation` 没有 `GREATER_THAN_OR_EQUAL_TO`。
- 最终做法：按真实最低价重刷标签（262 件里 76 件标签不符，`tagsRemove` / `tagsAdd` 逐条纠正），规则改回 tag 规则。现况：under-20 = **107** 件（$5.79–19.99）、20-50 = **136** 件（$20.14–47.98）、50plus = 19 件，三者相加正好 262。

### 四、三份正文 / FAQ / SEO

品类分布是全量统计出来的，不是估的（`fall-decor` 262 = Pillow Cover 58 / Dried 49 / Flameless 31 / Wreath 21 / Throw 18 / Banner 14 / Tree 11 / Kitchen Towel 11 / Runner 10 / Doormat 10 / Centerpiece 9；under-20 107 与 20-50 136 各自的分布见脚本输出）。每篇 5 条 FAQ、5–7 条区间内，正文不写死价格（仅 under-20 篇按集合定义提一次 under twenty），并各自内链到同族价格带 / 房间集合。写入后回读：`fall-decor` 1,096 字符 / `fall-decor-under-20` 920 / `fall-decor-20-50` 932，SEO 标题分别为 "Fall Decorations & Autumn Home Accents | ReeWii"、"Fall Decor Under $20 | ReeWii"、"Fall Decor $20 to $50 | ReeWii"。因规则修正改变件数，文案数字二次校正（148→107、101→136，品类计数同步改成 27/22/15 与 24/19/30/13/9）。

### 五、本轮最关键的发现：文案写进 descriptionHtml 却根本不渲染

三份正文与 FAQ 都写入并回读成功，但线上页面 Ctrl+F 搜不到任何一句 —— 原因是 **这两个模板里压根没有 collection-description 区块**：

- `fall-decor` 用 `templates/collection.fall-decor.json`（9 个自定义 fall 区块，无描述区块）。
- 两个价格带用 `templates/collection.price-band.json`，只有 `banner` + `product-grid`。
- 集合页 FAQ 不在 section 里，由 `layout/theme.liquid` 统一 render，所以 FAQ 一直看得见，正文一直看不见 —— 这也解释了为什么之前"空描述"问题感觉像是内容没写进去。

修法：把 `templates/collection.json` 里已验证可用的 `collection-description` 区块配置复制成 `rw_desc_01`，插到 price-band 的 product-grid 之后、fall-decor 的 editorial_quote 之后，PUT 200 并回读 order。线上验收：under-20 的 "The entry band of the fall shelf: 107 pieces…"、20-50 的 "The mid band is where the bigger fall pieces sit…"、fall-decor 的 "Autumn pieces for the rooms you actually sit in…" 全部命中。

顺带做了全站审计（43 个集合模板 × 1,018 个集合）：**11 个集合所在的 3 个模板缺这个区块**——`boho-furniture`（9 个集合：boho-furniture / rustic / traditional 等）、`christmas`、`new-year-2027`。三处同样补上 `rw_desc_01`，线上验证 `rustic`（"Bring the grounded warmth…"）与 `boho-furniture`（"Celebrate artisanal craftsmanship…"）正文已渲染。也就是说：这些集合之前即使写了正文也是白写。

### 六、验收

- 互链：3 页命中，卡片数与件数正确，无空标题自链接。
- 301：`/collections/shop-fall-decor` → `/collections/fall-decor` 正常。
- 价格带：107 / 136 件，价格区间与档位定义一致。
- 正文：3 个秋季页 + 2 个风格页线上命中。
- 校验：43 个模板 order 与 sections 一致（无 422）。

### 七、遗留

1. `fall-decor-under-20` / `20-50` 的 `apply_fall.py` 里 RULE_FIX 已改成 tag 规则，但脚本仍保留 VARIANT_PRICE 分支的历史注释，重跑前留意。
2. 首页体重（2.64 MB / 740 条内链 / 239 个去重集合）仍未动。
3. 风格标签乱打（如 "Modern Glam Nightstand" 同时进 boho 与 japandi）只做过量化，未修正归属。
4. 风格别名集合的删除/301 一条都没执行（`glam` 被 `sections/page-style-hub.liquid` 引用，删前须改引用）。
"""

MASTER_SEC = """
### 0.9 集合页互链 + 秋季集合 + 描述区块缺失修复（2026-12-19 夜）

- **互链板块上线**：`snippets/rw-related-collections.liquid` + `layout/theme.liquid` 挂载（FAQ 之下、页脚之上），43 个集合模板恢复干净。风格页 1 hub + ≤3 同风格换房间 + ≤4 同房间换风格；fall / holiday 走家族互链。三页实测通过。
- **秋季集合治理**：`shop-fall-decor` 与 `fall-decor` 商品集完全相同（jaccard 1.000）→ 建 301 后删除；两个价格带按真实最低价重刷 76 件标签，规则改回 tag；现况 107（$5.79–19.99）/ 136（$20.14–47.98）/ 19（50plus）= 262。
- **三份秋季正文 + 5 条 FAQ + SEO 标题**已写入并回读（1,096 / 920 / 932 字符）。
- **根因级修复**：`templates/collection.price-band.json` 与 `collection.fall-decor.json` 原本没有 `collection-description` 区块，导致 descriptionHtml 写了也不渲染。两处补 `rw_desc_01` 后线上命中。全站审计（43 模板 / 1,018 集合）另发现 3 个模板缺该区块（boho-furniture 9 个集合、christmas、new-year-2027），一并补齐并验证。
- **口径提醒**：以后判断集合正文"有没有写进去"，必须看线上渲染，不能只信 Admin API 的 descriptionHtml 回读；同理 FAQ 能看见也不代表正文能看见（FAQ 走 theme.liquid，正文走模板区块）。
- **待定**：首页体重、风格标签归属、风格别名集合的删除/301。
"""


def append(path, sec, marker):
    txt = io.open(path, encoding="utf-8").read()
    if marker in txt:
        print(os.path.basename(path), "already contains", marker)
        return
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(txt + sec)
    print(os.path.basename(path), "appended", len(sec), "chars -> new size",
          os.path.getsize(path))


append(LEDGER, LEDGER_SEC, "## 36.34")
append(MASTER, MASTER_SEC, "### 0.9 集合页互链")
