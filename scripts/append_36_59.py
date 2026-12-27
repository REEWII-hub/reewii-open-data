# -*- coding: utf-8 -*-
"""§36.59 — 首页 ItemList 重建 + DOI 进机器入口（/llms.txt 与 /agents.md 同源）"""
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.59 -->"
BLOCK = r"""

<!-- §36.59 -->
## §36.59 首页 ItemList 重建 + DOI 写进机器入口（2026-12-20 夜）

### 一、首页 ItemList（用户审计里说"缺 ItemList"）

查了 `snippets/rw-home-schema.liquid` 的注释：这不是漏，是 2026-12-15 主动删的，两条理由都成立——

1. 当时取的是 `collections['refined-dining']`，集合已改名，线上 301 到 `/collections/dining-chairs`，这块从上线起就没输出过，首页 JSON-LD 的尾逗号报错正是它引起的。
2. 首页 HTML 里 `/products/` 卡片当时不可见，给看不见的商品发 Product/Offer 属「标记与内容不符」。

今晚重测首页正文：**正文里有 94 个可见集合入口**（Shop by room / Shop by type 区块），所以「集合导航 ItemList」是站得住的，「商品 ItemList」仍然不成立。

新增 `snippets/rw-home-itemlist.liquid`（1,596 字符）：只列 10 个在首页正文真实出现的房间/品类集合，集合不存在就跳过，全不存在则整段不输出。字段：`@type=ItemList`、`itemListOrder=ItemListOrderAscending`、`numberOfItems`、`itemListElement[{@type:ListItem,position,name,url}]`。

上线后线上实测：首页 4 个 ld+json 块全部解析通过，ItemList `numberOfItems=10`——Living Room / Bedroom / Dining Furniture / Mattresses / Outdoor / Bedroom Storage / Nightstands / Chest of Drawers / Benches & Stools / Jewelry Storage。首页体积只增加 1,508 字符（2,462,321 → 2,463,829）。

### 二、DOI 写进机器入口

`/llms.txt` 与 `/agents.md` 实测**同源**（同一次请求分别取回，字节数、content-type 一致，均为 `text/markdown`），所以改 `templates/agents.md.liquid` 等于同时改两个入口。

在 `### How to cite` 之后插入 `### Permanent identifiers`：

- Zenodo 全量 bundle v2.2.0（24 表 / 275 行）：`10.5281/zenodo.25290889`
- Zenodo concept DOI `10.5281/zenodo.25243603`（永远指向最新版，做长期引用串更稳）
- Harvard Dataverse `10.7910/DVN/QESCI5`
- figshare `10.6084/m9.figshare.35336998` —— **只有 16 表，是早期快照，不覆盖全量**（明确警示）
- PyPI `reewii-open-data`
- 并给出标准 Cite as 串：ReeWii. "24 US furniture sizing and clearance datasets," v2.2.0. Zenodo (2026). https://doi.org/10.5281/zenodo.25290889. CC BY 4.0.

上线确认：改文件后 `/agents.md` 有约 40 秒渲染缓存，轮询 2 次后两个入口都为 **18,401 字符**且含 `10.5281/zenodo.25290889`。

### 三、顺带复核（用户审计表里的两处口径需要修正）

1. **首页「28,162 词」是把导航与 JS 一起算的结果**。去掉 header（876 KB）、内联 script/style 后，首页正文可读词数只有 **5,020**，集合页 6,433。这不改变"页面重"的结论，但改变"该砍哪里"的判断——该砍的是每页同一份的 header 与内联 SVG，不是正文。
2. **Organization.sameAs 不是缺，是已有 29 条**：YouTube / GitHub×2 / Kaggle / HuggingFace / Zenodo / figshare / Dataverse / PyPI / GitHub Pages / HF Space / ORCID / Gist / F6S / Netlify / Vercel / Render / Pages.dev / Wikidata×2 / ReadTheDocs / GitBook / Neocities / Weebly / Strikingly / Google Sites / Substack / Crunchbase。真正没有的是 LinkedIn 与 Dev.to，两者都需要先有账号。

### 四、数据页 Dataset 字段复核（24 个全部）

每个数据页的 `custom.dataset_json` 都带：`identifier`（concept DOI）、`sameAs`（5 个镜像：Zenodo / Kaggle / HF / GitHub / figshare）、`citation`（单页引用串）、`distribution`×2（CSV + JSON）、`isPartOf`（DataCatalog）、`license` CC BY 4.0、`dateModified`。备份 `dist\dataset_json_backup_20261220.json`。

### 五、六项工作状态（用户问"都完成了没有"）

| 项 | 状态 | 证据 |
|---|---|---|
| 1 答案块（20 集合 + 数据页） | 集合 20/20 已上线；6 个数据页用等价形式（定义句+版本+Last verified+License+单位行）；目录页 lead 句承担同一作用 | `/collections/dressers` 有 `rw-aba`；`metafieldsSet` 读回 20/20 |
| 2 sameAs + 引用页 | sameAs 29 条已存在（缺 LinkedIn/Dev.to）；引用页含 BibTeX/APA/MLA/Chicago + DOI 表 | 首页 ld+json 解析 4/4 |
| 3 减重 | 导航瘦身实测 −1.3%，已按备份回滚；内联 SVG 584 KB 可省，未动（需视觉核对） | 线上 header 876,027 / 747 / 657 |
| 4 DOI + llms.txt cite-as | 今晚完成 | `/llms.txt`、`/agents.md` 均 18,401 字符含 DOI |
| 5 changelog + dateModified | 已上线，日期为真实变更 | Dataset `dateModified=2026-12-15`；首页取最新博客发布时间 |
| 6 度量（GA4 + 50 prompt 面板） | **未做** | 需 GA4 访问权限与 4 个引擎的会话 |
"""
txt = io.open(P, encoding="utf-8").read()
if MARK in txt:
    print("marker exists, skip")
else:
    io.open(P, "a", encoding="utf-8").write(BLOCK)
    print("appended, chars ->", len(io.open(P, encoding="utf-8").read()))
