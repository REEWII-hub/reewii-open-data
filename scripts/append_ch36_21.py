#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Append §36.21 (GSC root-cause diagnosis) to the ledger and §0.2 to the summary."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(ROOT)
LEDGER = os.path.join(BASE, "REEWII-外链台账-2026-12-17.md")
SUMMARY = os.path.join(BASE, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_ANCHOR = "#### 三、当前口径（第三次修正后）"
LEDGER_HEADING = "### 36.21 reewii.com 真正的瓶颈：4.3 万 SKU 的自动导入目录（2026-12-18）"

LEDGER_BODY = """

前面几节修的都是"页面层面的可索引性"。这一节是第一次进 Google Search Console 看真实数据，结论比前面所有工作都重要：**reewii.com 被站级压制，问题不在外链，在商品目录。**

#### 一、GSC 原始数据（属性 `https://reewii.com/`，账号 reewiiin@gmail.com，数据日 2026/12/14）

- 所有已知网页：**1,490**
- 已编入索引：**8**
- 未编入索引：1,490（分 8 个原因）

| 原因 | 数量 |
|---|---|
| 已抓取 - 尚未编入索引 | 612 |
| 已被 robots.txt 屏蔽 | 476 |
| 备用网页（有适当的规范标记） | 144 |
| 网页会自动重定向 | 135 |
| 被"noindex"标记排除了 | 81 |
| 未找到 (404) | 39 |
| 被屏蔽了，因为会返回"未授权的请求"(401) | 4 |
| 由于遇到其他 4xx 问题而被屏蔽了 | 1 |

注意"已被 robots.txt 屏蔽 476"不是故障：Shopify 默认 robots 会挡 /cart/ /checkout /account /collections/*sort_by* /collections/*filter* 这类噪声 URL，属于正常。

#### 二、612 条"已抓取-尚未编入索引"的真实构成（GSC 导出 CSV 逐条统计）

| 路径 | 条数 |
|---|---|
| /products/* | 302 |
| /collections/*（其中 **196 条是 `/collections/<集合>/products/<商品>` 重复副本**） | 284 |
| /blogs/* | 12 |
| /pages/* | 10 |
| /cart /search /cdn /customer_authentication | 4 |

`/pages/` 那 10 条里包括我们自己的 6 个数据页：`furniture-clearance-dimensions`、`closet-depth-sizes`、`dining-table-sizes`、`mattress-sizes`、`sofa-sizes`、`open-data`。也就是说：**内容最好的一批页面也一起被压住了。**

#### 三、根因（Admin API 实测）

- `products/count.json` → **42,994** 个商品；published **42,979**，unpublished 仅 15
- Shopify 自动 sitemap：49 个子图，商品图每个约 1,000 条 → 约 **43,000 条商品 URL**
- 而 Google "所有已知网页"只有 **1,490** → **Google 忽略了 sitemap 里 97% 的 URL**
- 抽样 1,250 个商品看质量：描述中位数 308 词（不薄），但是
  - 标题重复 491 组（同款不同变体被拆成多个商品页）
  - `product_type` 149 种，中英混杂（"照明灯具""毯子及枕头""Optoelectronic Lamp"）
  - 标题开头带导入残留引号：`" Jameson Whiskey Barrel…`、`"24'' Green Bathroom Vanity…`、`' Outdoor Garden Gazebo…`
  - 品类跨出家具主线：威士忌桶、婚庆帐篷、商用搅拌机配件

这三条合起来就是 Google 判定的经典特征：**自动生成、重复、跨品类的海量薄页面 → 整站低质 → 连优质页面一起不给索引。**

#### 四、结论：外链不是当前瓶颈

250 条 dofollow、10 个自指镜像站、25 页技术全绿，这些都做对了，但在站级质量压制面前传不过去。**继续加外链的边际收益接近 0，必须先修站。** 之前"再加镜像站"的判断到这里应当停止。

#### 五、处置顺序（按性价比）

1. **砍目录（唯一治本）**：把非家具主线 SKU（威士忌桶、帐篷、搅拌机等）与重复标题组里的副本批量下架/归档，目标 4.3 万 → 2,000–5,000。下架后 Shopify 自动把它们从 sitemap 移除，抓取预算立刻回到真正的内容页。
2. **修标题**：去掉开头残留引号；`product_type` 统一英文；重复标题合并。
3. **把 25 个数据页重新交给 Google**：GSC 网址检查 → 请求编入索引（每属性每天约 10 条配额），每天 10 条，3 天覆盖完。
4. 站级质量信号翻转后（通常 4–8 周），再回到外链与镜像层。

#### 六、今天已经做的

- `/pages/log-in-to-view-price`（价格门槛工具页，无搜索价值）加 Shopify 原生 `seo.hidden=1`，线上实测 `robots=noindex,nofollow`。写法：metafield `namespace=seo, key=hidden, type=integer, value=1`，Shopify 自己输出 noindex，不需要改主题。
- 新增脚本：`audit_catalog_full.py`（目录规模统计）、`set_page_noindex.py`（noindex 开关，默认 dry run）、`bulk_catalog_audit.py`（GraphQL 批量版，暂不可用）。
"""

SUMMARY_BODY = """

## 0.2 GSC 实测：瓶颈在商品目录，不在外链（2026-12-18）

打开 Google Search Console（属性 `https://reewii.com/`）后的真实数字：

| 指标 | 数值 |
|---|---|
| 所有已知网页 | 1,490 |
| 已编入索引 | **8** |
| 未编入索引 | 1,490（8 个原因，最大桶"已抓取-尚未编入索引"612） |

而 Shopify Admin API 报的商品总数是 **42,994**（published 42,979），sitemap 里约 **43,000** 条商品 URL。**Google 只认了 1,490 个，等于忽略了 97%。**

抽样 1,250 个商品：标题重复 491 组、`product_type` 149 种且中英混杂、标题开头带导入残留引号、品类跨到威士忌桶/婚庆帐篷/商用搅拌机。

**判断：整站被判为自动生成的低质目录，站级压制，连 25 个高质量数据页都拿不到索引。** 外链建设的收益被这一层吃掉。

处置顺序：砍目录 → 修标题 → GSC 请求编入索引 → 再回外链。详见台账 §36.21。
"""


def append(path, anchor, heading, body):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    if anchor not in text:
        raise SystemExit("anchor missing in " + os.path.basename(path))
    if heading in text:
        raise SystemExit("section already present in " + os.path.basename(path))
    text = text.rstrip("\n") + "\n" + body
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("appended", os.path.basename(path), len(text.encode("utf-8")), "bytes")


if __name__ == "__main__":
    append(LEDGER, LEDGER_ANCHOR, LEDGER_HEADING, LEDGER_BODY)
    append(SUMMARY, "## 0.1 ", "## 0.2 ", SUMMARY_BODY)
