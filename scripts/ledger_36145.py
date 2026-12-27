# -*- utf-8 -*-
"""Append the 2026-12-27 product SEO title pass to the ledger."""
import io

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TEXT = u"""
## §36.145 商品 SEO 标题全量收口（46,455 个商品，2026-12-27）

**目标**：把重复的 `seo.title` 变成可区分的标题、给空标题的商品补上标题，同时不重写团队已写好的唯一标题。

**规则（v7，`scripts/dedupe_product_seo_titles.py`）**
- 重复组：保留原标题，追加一个真实属性——优先变体 `selectedOptions` 里颜色/材质/尺寸词，其次 handle 中的同类词；属性必须在白名单（颜色、材质、尺码、尺寸数字）内，`Light`/`Dark`/`Round`/`Style A` 这类单独形容词与 SKU 形态串一律丢弃。
- 品牌后缀位置：原标题以 `| REEWII` 结尾时，属性插在品牌前（`Title - White | REEWII`），不再出现 `Title | REEWII - White` 这种断句。
- 空标题：从商品标题派生，62 字符内截断（优先在逗号处收，其次词界），剔除 `with/and/for/in` 等悬空尾词。
- 长度上限 70 字符；任何会超长的追加都跳过，绝不截断团队手写标题。

**写入结果**
- 三轮 apply 合计 9,696 + 1,493 + 2,003 + 401 + 271 = 13,864 次写入（含重试），最终 `updated 271 errors 0`。
- 去重前后：重复标题组 **2,167 → 888**；落在重复组里的商品 **6,272 → 2,532**；空标题 **8,382/8,382 写入成功**（其中 182 条 Shopify 侧拒收，见下）。
- 品牌尾顺序修正 `scripts/fix_brand_tail_order.py`：一次性重写 2,097 条，实际成功 1,869，复跑 `to rewrite 0`。
- 线上抽验：`marquee-letters-3ft-…-3000k` 页面 `<title>` = `Marquee Letters | REEWII - White - 3 FT – ReeWii`；`white-4-shelves-storage-cabinet` 仍是商品标题（属下面 182 条拒收名单）。

**两个 Shopify 侧硬事实（踩坑记录）**
1. `productUpdate` 的正确形状是 `productUpdate(product: {id: $id, seo: {title: $t}})`；写成 `productUpdate(id: $id, product: …)` 会报 `Field 'productUpdate' doesn't accept argument 'id'`。
2. 少数商品写入 `seo.title` 返回 `userErrors: []` 但回读为 `null`——不是字符问题（引号、英寸符号单独测试都能落库），是这批商品（多为 vanity / armoire 类目）本身被 Shopify 拒收，计 182 个，占 0.39%，按商品合并或人工补写处理。

**日常化**
- 新建本地定时任务「商品SEO标题每日补齐去重」，每天 04:20 跑 `--refresh --apply`，把新进商品的空标题补齐、新出现的重复组追加属性，并把当次数值追加到本台账。首次触发 2026-12-28 04:20。

**仍未处理（需业务拍板）**
- 2,650 个「同款同配置、无任何可读属性可区分」的商品仍共用标题，属于商品合并决策，不是文案问题。
- 13 个带 ` (2)` 的集合标题仍与兄弟集合撞名。
"""

with io.open(PATH, "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT))
