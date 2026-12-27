# -*- coding: utf-8 -*-
"""Idempotent append: section 36.54 (dup-pair consolidation attempt + batch 3)."""
import io, json, os

DOC = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
MARK = "<!-- §36.54 -->"

b3 = json.load(io.open(BASE + r"\dist\product_meta_desc_batch3.json", encoding="utf-8"))
BLOCK = MARK + r"""
## §36.54 重复集合合并（做了 301，但受阻于无法下架）+ Meta 第三批

### 重复集合的 5 对复核结果（本次实测，不是历史结论）
| 退役侧 | 保留侧 | 商品重叠 | 判断依据 |
|---|---|---|---|
| bathroom-storage | bath-and-laundry-bathroom-storage | 66/66 = 100% | 保留侧正文 930 字符 |
| bath-accessories-cat2 | lighting-bulbs-and-accessories | 55/55 = 100% | 内容实为灯饰配件，名字错 |
| office-storage-light | holiday-light-storage | 56/57 = 98% | 保留侧 76 件更大 |
| fall-gift-basket | fall-gifts | 20/20 = 100% | 两侧正文均为空；fall gifts 词更宽 |
| fall-dish-cloths-dish-towels | fall-kitchen-textiles | 11/11 = 100% | 保留侧 SEO 标题已写 dish towels |

### 已写入：5 条 URL 重定向（`urlRedirectCreate`）
`/collections/<退役> -> /collections/<保留>`，全部用 `urlRedirects` 回查确认 path/target 一致（5/5）。
回滚：`urlRedirectDelete`，清单见 `dist\dup_collection_301_applied.json`。

### 关键发现：Shopify 重定向不会覆盖仍然发布的集合
带浏览器 UA 实测，5 个旧 URL 仍返回 **200**（不是 301）——Shopify 先匹配资源再匹配重定向，只要集合还 published，重定向就不生效。
因此本批合并**尚未真正完成**，卡在"下架"这一步：
- `publishableUnpublish` 需要 `write_publications`，当前 app scope 没有（只有 read/write_products、read/write_content、read/write_themes、read/write_online_store_navigation）；
- `CollectionUpdateInput` 里没有 published 字段（已 introspect 确认）；
- Chrome（Brand ReeWii）没有 Shopify admin 登录态（跳 login?errorHint=no_cookie_session），Firefox 本次启动是空窗口，无法代点"销售渠道→Online Store"取消勾选。
→ 待用户二选一：①给 app 加 `write_publications` 并重新授权，我一条命令批量下架；②他自己在后台把这 5 个集合的 Online Store 渠道取消勾选（重定向已就位，取消后立刻生效）。

### 风格集合的又一处结构问题（只记录，未动）
`shop-by-style` 下同一风格里 kitchen 与 dining-room 两条几乎同货：
farmhouse-kitchen vs farmhouse-dining 41/48 = 85%；contemporary 47/48 = 98%；mid-century-modern 38/41 = 93%。
商品本身多是餐桌/厨房中岛，两条名字都说得通，属"规则没拆分"而非垃圾页。建议按 kitchen = 中岛/餐车/备餐储物、dining = 餐桌/餐椅/套系 拆规则，等拍板。
（历史清单里写的 farmhouse-dining / contemporary-dining / mcm-dining 是简写，真实 handle 为 `farmhouse-dining-room-furniture`、`contemporary-dining-room-furniture`、`mid-century-modern-dining-room-furniture`。）

### Meta Description 第三批：29 条
候选 #67–#96，浴室柜为主（含 8 条视频商品）+ 衣柜/五斗柜/餐桌套系。29/29 读回一致、0 报错，长度 140–151。
其中 #88（`video-30-inch-bathroom-vanity-with-2-doors-2-drawers`）与 #87 标题、规格几乎完全一致，判为疑似重复上架，**故意不写**，留待去重时一并处理，避免两条一样的 meta。
累计手写 Meta：**95 条**（batch1 36 + batch2 30 + batch3 29）。回滚：`dist\product_meta_desc_batch3.json`。
"""
doc = io.open(DOC, encoding="utf-8").read()
if MARK in doc:
    print("already appended")
else:
    io.open(DOC, "a", encoding="utf-8").write(BLOCK)
    print("appended ->", os.path.getsize(DOC), "bytes")
