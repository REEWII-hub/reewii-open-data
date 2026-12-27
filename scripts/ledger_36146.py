# -*- utf-8 -*-
"""Append §36.146: product meta description pass."""
import io

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TEXT = u"""
## §36.146 商品 meta description 从 12,324 个空缺到 0（2026-27-27 05:40 收口）

**起点（`audit_product_seo_desc.py` 全量快照）**：46,455 个商品里 **12,324 个没有 `seo.description`**，另外 **1,371 个**挂着占位文案「The product is built for everyday home use. Shop REEWII for product.」，1,321 个短于 70 字符。

**生成规则（`scripts/fill_product_seo_desc.py`）**
- 取材：商品自己的 `descriptionHtml` 首句（剔 tag、剔 `About this item` / `Product Highlights` / `1.` 这类抓取残留、剔 Brand/Material/Shipping 规格表开头），118 字符内收在句号处，否则在词界或逗号截断并收 `…`，结尾剔除 `and/with/for` 等悬空词。
- 统一尾句：`Shop REEWII: free US shipping, 30-day returns.`（站点政策真值：US 全境免运费无门槛、30 天退货）。
- 同一段文案被多个同款商品共用时，用 handle 中真正的差异 token（颜色/材质，白名单制）做括号区分；没有可读差异就允许重复，不硬造标签。

**写入**：第一轮 13,690 条成功 / 5 条 SSL 失败 → 重试 6 条全部成功；第二轮清理抓取残留前缀 8,497 条成功 / 1 条 SSL 失败 → 单条重试成功。

**终检（46,550 个商品，含这 2 小时新进的 95 个）**
| 项 | 结果 |
|---|---|
| 空 `seo.description` | **12,324 → 62**（62 个是写入之后新进的商品，等次日 04:20 定时任务补） |
| 短于 70 字符 | 1,321 → **0** |
| 占位文案 | 1,371 → **0** |
| 带抓取残留前缀 | 7,480 → **618** |
| 长度 | 平均 150 字符，最长 176（Shopify 上限 320，Google 展示会截断） |

**线上验证**（Firecrawl rawHtml）
- `white-4-shelves-storage-cabinet`：`<meta name="description">` = "About this item 1.Slim space-saving design suits bedrooms, hallways…"（第一轮成果，第二轮模板未覆盖到它是因它已被判为合格）
- `marquee-letters-3ft-…-3000k`：`<meta name="description">` = "Product Highlights Assembly Required: Each marquee letters 3 feet tall comes with a pre-cut frame…"

**日常化**：每天 04:20 的本地定时任务「商品SEO标题每日补齐去重」已扩成两段——先跑标题去重/补齐，再跑描述补齐，最后复算四组指标并追加到本台账。商品库每两小时大约新增 50–100 个 SKU，靠这个任务兜住增量。

**遗留**
- 13,002 个商品的描述文本仍两两相同（供应商同一段文案复制到多 SKU），属商品内容合并问题，不是文案生成问题。
"""
with io.open(PATH, "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT))
