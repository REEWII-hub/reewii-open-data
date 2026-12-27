# -*- coding: utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.129 2026-12-26 /pages/* 结构化数据补口：20 页 WebPage 族 + 3 页面包屑

**盘点（`scripts/audit_pages_schema_full.py`，127 页全量、8 线程，0 fetch error）**
改前：BreadcrumbList 124/127（缺 contact、log-in-to-view-price、seasonal）；WebPage 族 107/127（缺 20 页）；FAQPage 106/127。

**补法**：不逐页手改，做了一层通用基础设施。
1. 新建 `snippets/rw-page-webpage-schema.liquid`（1568 字符）：按 handle 白名单输出节点，白名单外不输出，所以能安全挂到通用模板 `templates/page.json` 上而不影响其它页。类型按页面性质分：ContactPage（contact）、AboutPage（about / about-us）、TechArticle（open-data-changelog / apartment-furniture-clearance-chart / ada-vs-design-guideline-clearance 这三张 6.6 万字级参考长文）、其余 WebPage。字段给 @id（url#webpage）、url、name、description（custom.meta_description 回落标题）、inLanguage、dateModified（page.updated_at）、isPartOf WebSite。
2. 面包屑不复写新代码：直接复用主题原有 `rw-breadcrumbs` section（它 render `snippets/breadcrumbs.liquid`，与 main-page 行为一致），补到 `page.contact.json` / `page.seasonal.json` / `page.b2b-registration.json`。
3. 挂载模板 12 个：page.json、page.content.json、page.about-us.json、page.bulk-order.json、page.interior-design-service.json、page.legal.json、page.winter/spring/summer/fall.json、page.seasonal.json、page.contact.json、page.b2b-registration.json。单次 `themeFilesUpsert` 写 14 个文件（1 snippet + 13 模板），userErrors 空。

**结果**：BreadcrumbList 127/127、WebPage 族 127/127、FAQPage 106/127（剩 21 页是法律/工具/参考页，本轮只补类型节点不加 FAQ）。备份在 `theme_snapshot/pdp/_original__templates__page.*.json`。

**巡检加固**：`geo_entry_issues()` 新增第 5 项断言——抽样 contact / seasonal / log-in-to-view-price / refund-policy / open-data-changelog / about / bulk-order，要求至少含一个 WebPage 族类型，前三者还必须含 BreadcrumbList。当日跑：站内 28/28 PASS、PDP 3/3、站外 9/10（仅 Kaggle，账号归属）、GEO entry PASS。

**踩坑**：`audit_pages_schema_full.py` 的族判定一开始漏了 TechArticle，导致三张参考页被误报「缺 WebPage」；族列表补上 TechArticle 后归零。以后扩展 schema 类型时记得同步这份白名单。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
