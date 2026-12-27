#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Append section 36.19 (on-page audit of the 25 reewii.com data pages)."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(os.path.dirname(ROOT), "REEWii-外链台账-2026-12-17.md")
LEDGER = os.path.join(os.path.dirname(ROOT), "REEWII-外链台账-2026-12-17.md")

ANCHOR = "后续权重应投向内容唯一的第三方平台。"
HEADING = "### 36.19 站内体检：25 个数据页的技术面与 8 条超长标题（2026-12-18）"

BODY = """

外链修完，把目标站自己查了一遍——`scripts/audit_reewii_pages.py` 逐页抓 25 个 `/pages/` 的原文，抽 title 长度、description 长度、canonical、robots、JSON-LD 类型、H1 数、FAQPage 条数、内链数、正文字数。

#### 一、结论：技术面本来就是干净的

| 检查项 | 结果 |
|---|---|
| HTTP | 25/25 = 200 |
| canonical | 25/25 自指 |
| meta robots | 无 noindex |
| FAQPage | 25/25 各 7 条问答（符合 5–7 条规范） |
| description | 25/25 落在 148–160 字符 |
| 正文词数 | 3,578–6,197（最薄的 nightstand 3,578） |
| sitemap | `/sitemap_pages_1.xml` 共 121 个 page loc，25 个目标页全在（`ALL 25 PRESENT`） |
| robots.txt | Shopify 平台级文件，页面类 HTML 明确 crawlable |

唯一不合格：**8 页 title 超过 60 字符**（61–69），SERP 会被截断。

#### 二、标题机制（改之前先摸清楚，否则会白改）

`layout/theme.liquid` 第 127–149 行的逻辑：

```liquid
<title>
  {%- if rw_seo_title != blank -%}{{- rw_seo_title -}}
  {%- else -%}
    {{ page_title }}
    {%- if page_title.size < 49 -%}
      {%- unless page_title contains shop.name %} &ndash; {{ shop.name }}{% endunless -%}
    {%- endif -%}
  {%- endif -%}
</title>
```

两条关键推论：

1. `<title>` 输出的是 `page_title`，而 Shopify 会自动用 **`global.title_tag` metafield** 替换 `page_title`。所以改 `<title>` 的正道是写 `global.title_tag`，**不动 page.title，H1 就不会被牵连**。
2. `page_title.size < 49` 时才追加 ` – ReeWii`。因此新标题统一控制在 **49–60 字符**：既不触发后缀，也不会被 SERP 截断。

顺带发现这 8 页本来就有 `global.title_tag`（之前做过 SEO），只是长度超，所以是 PUT 覆盖而不是新建。

#### 三、8 条标题的实际改动

| 页面 | 原（字符） | 新（字符） |
|---|---|---|
| coffee-table-sizes | Coffee Table Size by Sofa: 42-56 in, 24 in Deep, 104 in Floor（69） | Coffee Table Size: 42-56 in Wide, 24 in Deep, 104 in（52） |
| kitchen-island-aisle-width | Kitchen Island Aisle Width: 108 in for One Cook, 138 in with Seating（74） | Kitchen Island Aisle: 108 in Solo, 138 in with Seats（56） |
| desk-chair-clearance | Desk Clearance: 102 in of Floor for a 48 in Desk（48） | Desk Clearance: 102 in of Floor for a 48 in Desk Top（52） |
| curtain-rod-length | Curtain Rod Length: 72 in Rod and 144 in of Fabric for a 60 in Window（74） | Curtain Rod Length: 72 in Rod, 144 in Fabric, 60 in（51） |
| wall-art-hanging-height | Wall Art Hanging Height: 55 in Over a Sofa, 57 in on a Bare Wall（65） | Wall Art Height: 55 in Over a Sofa, 57 in Bare Wall（51） |
| bathroom-vanity-clearance | Bathroom Vanity Clearance: 30 x 48 in Floor and a 60 in Circle（64） | Vanity Clearance: 30 x 48 in Floor, 60 in Turn Circle（53） |
| dining-chair-pullout | Dining Chair Pull-Out: 30 in to Sit, 60 in to Pass, 66 in for ADA（65） | Dining Chair Pull-Out: 30 in to Sit, 66 in for ADA（50） |
| laundry-clearance | Washer and Dryer Clearance: 58 x 72 in for a Side-by-Side Pair（64） | Washer and Dryer Clearance: 58 x 72 in Side-by-Side（51） |

原则：**数字优先，形容词全砍**。这些页的差异化就在具体英寸数，标题里必须留数字；"for One Cook""on a Bare Wall""for a Side-by-Side Pair" 这类修饰在正文和 description 里都还在，标题里不必重复。

写入后 25 秒复核：`title>60 = 0`，其余四项仍全绿。

#### 四、脚本

- `scripts/audit_reewii_pages.py` —— 25 页技术面体检，输出 `dist/reewii-page-audit.json`
- `scripts/set_page_title_tag.py` —— 写 `global.title_tag`，默认 dry run，`--apply` 才写；每条断言 49–60 字符
- `scripts/inspect_title_logic.py` —— 拉 `layout/theme.liquid` 看 title 生成逻辑（改标题前必跑）
"""


def main():
    if not os.path.exists(LEDGER):
        raise SystemExit("ledger not found")
    with open(LEDGER, "r", encoding="utf-8") as fh:
        text = fh.read()
    if ANCHOR not in text:
        raise SystemExit("anchor missing")
    if HEADING in text:
        raise SystemExit("section already present")
    new = text.rstrip("\n") + "\n" + BODY
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new)
    print("appended, bytes:", len(new.encode("utf-8")))


if __name__ == "__main__":
    main()
