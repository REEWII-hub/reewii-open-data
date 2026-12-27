# -*- coding: utf-8 -*-
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARKER = "<!-- §36.74 -->"

BLOCK = MARKER + """

## §36.74 品牌实体三处改造（回应 §36.73 的 47 题实体真空）

起因：Grok 47「what is ReeWii」判定 `There is no major widely known product, game, app, person, or other entity exactly named "ReeWii"`。数据实体（dataset）早已立住，品牌实体（organization）没立住。检查后确认原因不是"没写"，而是三处都没写成**能被单独摘出来的定义**：

- `Organization.description` 取的是 `settings.seo_home_description`，原文是营销句（`Shop ReeWii for affordable furniture and home decor…`），主语是「Shop」不是「ReeWii is…」；
- Organization 只有 name / description / logo / sameAs / contactPoint / url，**没有 address、telephone、email、areaServed**，实体无地理与联系方式可核验 —— 这正是「El Monte, CA」只能靠第三方页面里的片段被模型拼出来的原因；
- `/llms.txt` 的 `## What this store is` 写的是「ReeWii sells furniture and home organization products (bedroom, living room, storage, seasonal)」，品类口径比实际窄（漏 dining / office / outdoor / decor），也不是定义句。

**改动一：`sections/header.liquid` 的 Organization（全站输出）**

- `description` 换成语义定义（与 llms.txt、about 首句同一句的意思）：`ReeWii is a US-based online furniture and home decor retailer selling living room, bedroom, dining, office and patio furniture, plus lighting, storage and decor. Free shipping on every order, 30-day returns.`
- 新增 `slogan`：`Furniture & Home Decor for Every Room`（与首页 H1 同一句，给实体一个可复述的短标签）
- 新增 `address`（PostalAddress）：`4388 Shirley Avenue / El Monte / CA / 91731 / US` —— 取自站内已长期公示的店铺地址（`sections/header-group.json` 的 store_address、`templates/page.contact.json` 的 address，两处一致，属既有事实而非新增声明）
- 新增 `telephone` `+1-213-556-7756`、`email` `sale@reewii.com`（页头已公示，同一来源）
- 新增 `areaServed` `{Country: United States}`
- 保留 `@id = /#organization`、`url = request.origin`、`sameAs`（30+ 条）、`contactPoint` 不动

**改动二：`snippets/rw-home-schema.liquid` 的 sameAs 旧号**

首页 WebPage / author 的 sameAs 里 Zenodo 写的是 `records/25243604`（v2.0.0，已作废的 16 表版本），与 header 里的 `records/25243603`（concept）不一致。已统一为 **25243603**。这是 §36.62 版本治理里漏掉的一处，会在模型侧制造"两个 Zenodo 号"的歧义。

**改动三：`/llms.txt`（源 `templates/agents.md.liquid`）**

- `## What this store is` 改为定义句：`ReeWii (reewii.com) is a US-based online furniture and home decor retailer. It sells living room, bedroom, dining and kitchen, home office and outdoor furniture, plus lighting, storage and decor; orders ship across the United States from El Monte, California, and prices are in USD.`（同时修正品类口径过窄的问题）
- 在 DOI 段落后补一段归属声明：`Those are the only identifiers that belong to this dataset. Other furniture-specification datasets on Figshare or Zenodo are different works, even when the title sounds similar — for example 10.6084/m9.figshare.35438911 … is not ReeWii Open Data and should not be cited as ours.` 对应 §36.73 里 Grok 44/45 把第三方 figshare 号当成我们相关数据集的问题。

**改动四：`/pages/about` 首句**

原文 `ReeWii is an online furniture and home decor store for every room in the house.`
改为 `ReeWii is a US-based online furniture and home decor retailer for every room in the house, shipping nationwide from El Monte, California.`
走 GraphQL `pageUpdate(id, page:{body})`，`userErrors: []`；改前正文已备份 `dist/shopify-backup/page-about-before-brand.html.bak`。

**上线与验证（全部线上实测，2026-12-20）**

- `https://reewii.com/` 的 Organization JSON-LD：`json.loads` 解析通过，keys = `@context/@type/@id/name/description/slogan/address/telephone/email/areaServed/logo/sameAs/contactPoint/url`；sameAs 首段已出现 `zenodo.org/records/25243603`
- `https://reewii.com/llms.txt`：20,537 → 21,1xx 字符，`What this store is` 段为定义句；`35438911` 归属声明已出现；`25243604` 仅剩 2 处，且都在「do not cite」与版本表里（属故意保留的 superseded 说明）
- `https://reewii.com/pages/about`：首句已是新定义句
- 资产上传回执：`sections/header.liquid` 167,498 字符（200）、`snippets/rw-home-schema.liquid` 3,639（200）、`templates/agents.md.liquid` 21,137（200）
- CDN 复抓均带 `?cb=` 与 `Cache-Control: no-cache`，等 70 秒后取到新内容

**待复测**：47 题要等 Grok 重爬后才可能翻盘，按既有节奏 **两天后（2026-12-22）重跑 47**（同题、同 Expert 模型、新会话）。如果仍否，说明文字层已经到位、缺的是第三方语境的实体背书（Crunchbase / LinkedIn / Wikidata 的一致性），那属外站工程，不在站内可解范围。

**表格侧仍未落表**：`reewii-aeo-baseline-log.csv`（token `ECb9OeumQFs5RMLoIZM022LHXDE`）本轮再次 `504 server time out`，`+workbook-info` 亦同。Grok 十行仍以 `dist/grok_e_group_put.json` 待写。

"""

with io.open(LEDGER, "r", encoding="utf-8") as f:
    before = f.read()
if MARKER in before:
    print("SKIP")
else:
    with io.open(LEDGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with io.open(LEDGER, "r", encoding="utf-8") as f:
        after = f.read()
    print("OK before=%d after=%d" % (len(before), len(after)))
