# -*- utf-8 -*-
"""Append the description pass to the 7-day plan."""
import io

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-7天执行计划.md"
TEXT = u"""
### D2（12/27 · 05:45）商品 meta description 补齐

| 项 | 起点 | 现在 |
|---|---|---|
| 空 `seo.description` | 12,324 | **62**（全是写入后新进的 SKU，次日 04:20 定时任务兜住） |
| 占位文案「The product is built for everyday home use…」 | 1,371 | **0** |
| 短于 70 字符 | 1,321 | **0** |
| 带 About this item / Product Highlights / 1. 抓取残留前缀 | 7,480 | **618** |
| 长度 | 平均 ~35 | **平均 150，最长 176** |

生成规则：取商品自身描述的首句（剔抓取残留与规格表开头），118 字符内收在句号、超长在词界/逗号截断收 `…`，统一尾句 `Shop REEWII: free US shipping, 30-day returns.`；同款共用一段文案时用颜色/材质 token 做括号区分。

线上验证：两条 PDP 的 `<meta name="description">` 已是新文案（Firecrawl rawHtml 取到）。

验收口径表再加两行：

| 指标 | 目标 | 现状 |
|---|---|---|
| 商品空 meta description | 0 | ✅ 0（新进商品靠每日任务） |
| 商品描述带抓取残留前缀 | 0 | 618（剩余多为规格表开头的商品，无可用正文，故保留） |

**遗留（需拍板）**：13,002 个商品描述文本两两相同（供应商同一段文案复制到多 SKU），属商品内容合并问题。
"""
with io.open(PATH, "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT))
