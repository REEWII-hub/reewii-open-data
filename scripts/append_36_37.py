# -*- coding: utf-8 -*-
"""Append the browser verification record (§36.37) to the ledger."""
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

SEC = """
---

## 36.37 互链与 noindex 的浏览器实测（2026-12-20 凌晨，Firefox + Chrome）

§36.36 留下的两项「卡在 CU_PAUSED 无法验收」已补验完成。

### 一、互链板块线上渲染（线上主题，非草稿）

先在 Firefox 里发现预览条挂着 `Copy of Maximize - Setup phase -FC-180 / Draft`，说明那个窗口带 `preview_theme_id` 预览 cookie，看到的是草稿副本不是线上。点「Exit preview」后复位到线上主题再验。

| 集合 | 每页卡片 | 实测链接（顺序即渲染顺序） | 结论 |
|---|---|---|---|
| `nightstands` | 5 | bedroom-furniture → boho-nightstands → shop-bedroom → bedroom-storage → bed-frames | 与 metafield 完全一致 |
| `fall-decor`（262 件） | 8 | under-20 → 20-50 → fall-living-room → fall-front-door → fall-throw-pillow-covers → fall-dried-plants → fall-flameless-candles → dried-flowers | 家族优先、无 `lighting` 抢首位 |

块位置：紧跟 FAQ 之下、页脚之上，标题 `Explore related collections`，卡片带商品数（如 "Fall Front Door & Porch 45 items"）。

### 二、noindex 是否真的输出

用浏览器在页面上下文里读 head（`document.querySelector('meta[name=robots]')`），比拉 view-source 稳得多：

| 集合 | metafield `custom.seo_noindex` | head 里的 robots | 结论 |
|---|---|---|---|
| `kitchen-knives`（4 件） | true | `noindex,follow` | 生效 |
| `bedroom`（3,117 件） | 无 | 无 robots 标签 | 未被误伤 |

主题侧交叉核对：全主题 385 个 liquid 资产里只有 `layout/theme.liquid` 两处会输出 robots，一处是 `blog and current_tags`，一处是 `template.name == 'collection' and collection.metafields.custom.seo_noindex.value == true`。GraphQL 侧 `SEO` 类型只有 `title` / `description` 两个字段，没有别的隐藏开关可导致误 noindex。

### 三、这轮踩到的坑（下次直接用）

1. **Firefox 刚导航完立刻 getState 会读到上一页**。第一次查 `bedroom` 源码时看到 `noindex,follow`，一度以为整站被误 noindex；其实是上一页 `kitchen-knives` 的残留。判断依据要看窗口标题或文档 URL 是否已经变成目标页，不能只看 AX 里有没有关键字。
2. **view-source 会拖垮浏览器**。Shopify 集合页 HTML 是几十万节点，Firefox 读完整 AX 树后 UIA 直接卡死（`TARGET_UNRESPONSIVE`，等 60 秒也不恢复），Chrome 在同一页面直接 `Out of Memory` 崩溃。改用 `javascript:document.title=(document.querySelector("meta[name=robots]")||{content:"NOROBOTS"}).content` 这类地址栏 JS：返回值是字符串时浏览器会用这段文本替换文档，AX 里直接看到 `noindex,follow` 或 `NOROBOTS`，几十字节就够，不碰源码。
3. **Chrome 地址栏输入会被建议列表吃掉 Enter**。导航完要按一次 `Escape` 关掉联想再 `Return`，否则 JS 不执行；长 URL 用 `setValue` 写地址栏比逐字敲稳。
4. **`redirects.json` 单页查询会让老 301 假阴性**（已在 §36.36 记过），必须 `since_id` 翻页，本站 44 页。
"""

txt = io.open(LEDGER, encoding="utf-8").read()
if "## 36.37" in txt:
    print("already present")
else:
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(LEDGER, "w", encoding="utf-8", newline="\n").write(txt + SEC)
    print("appended ->", os.path.getsize(LEDGER), "bytes")
