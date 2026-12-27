# -*- coding: utf-8 -*-
"""§36.55 — GEO 第1、2项落地（答案块 + 引用页 + sameAs 复核）"""
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.55 -->"
BLOCK = r"""

<!-- §36.55 -->
## §36.55 GEO 深化第 1、2 项落地（2026-12-20 夜）

### 1) 集合页可引用答案块（20 个头部集合）

主题新增 `snippets/rw-answer-block.liquid`（读 `collection.metafields.custom.answer_block` 与 `custom.answer_note`，无数据完全不渲染），并在 `layout/theme.liquid` 中 hero 之后按 `template.name == 'collection'` 注入。线上 MAIN 主题 192958988582，改前布局备份 `dist\theme_layout_before_answer_block.liquid`。

20 个集合写入 `custom.answer_block`（41–53 词 / 240–309 字符，含尺寸区间、件数口径、单位）与 `custom.answer_note`（"Units: inches as stated in listing titles. N listings scanned 2026-12-20..."），`metafieldsSet` 读回 20/20 一致。线上验证 `https://reewii.com/collections/dressers` 渲染出 `rw-aba` 区块。文案与依据：`dist\answer_block_grounding.json`、`scripts\write_answer_blocks_collections.py`。

7 个开放数据页判定为**已有等价物**：每页开头 "The short version: ..." 已具数字 + v1.0.0 + Last verified 日期 + CC BY 4.0，再叠第二份答案块属重复内容，故未写入。

### 2) 引用页 + 引用入口

新建 page `/pages/cite-reewii-open-data`（id 173672923430，已发布，标题 "Cite the ReeWii Open Data | ReeWii"，正文 13,348 字符）：一句式可引用声明、单行引用串、24 个数据集的纯文本引用表（含稳定 key `reewii-<handle>`）、BibTeX 三例（mattress-sizes / closet-depth-sizes / furniture-clearance-dimensions）、APA 7 / MLA 9 / Chicago 17、引用时该带什么（版本+日期、单位、编辑性常数、seats vs seats_max、不得编造行）、永久标识与镜像（GitHub、Zenodo 25243603、figshare 10.6084/m9.figshare.35336998、Harvard Dataverse 10.7910/DVN/QESCI5、PyPI、目录页）、机器入口（llms.txt、agents.md）、更正政策。

站内引用入口：27 个数据集页 + 目录页共 **28 个页面** 在 TOC 下方插入一行 "How to cite this dataset" 链接，读回 28/28 命中，线上抽查 open-data / mattress-sizes 均含该链接（`dist\cite_link_apply.json`）。

`templates/agents.md.liquid` 的 "### How to cite" 段后补一行指向引用页（BibTeX/APA/MLA/Chicago + 永久标识），`themeFilesUpsert` 成功，线上 `/agents.md` 200 且含该链接（17,353 字符）。

Organization `sameAs` 复核：此前已完成，`snippets/rw-org-sameas.liquid` 已输出 GitHub / Kaggle / HF dataset + space / Zenodo / figshare / Dataverse / PyPI / ORCID / Wikidata×2 / readthedocs / gitbook / netlify / vercel / onrender / pages.dev / neocities / weebly / strikingly / sites.google / substack 等 27 条，本轮未重做。

### 未完成的核实

`https://zenodo.org/records/25243603` 与 `https://doi.org/10.6084/m9.figshare.35336998` 的真实标题**仍未人工核验**：本机 zenodo.org DNS 解析失败、figshare API 403。引用页目前只把它们列为"同一批数据的永久标识/镜像"，未断言各自覆盖哪个数据集——要写"仓库级 DOI 覆盖 24 个数据集"这类话必须先联网核实记录内容。

### 顺带发现

`/llms.txt`（17,100 字符，200）由 Cloudflare 侧返回，不属于主题资产（theme files 查 assets/llms.txt、templates/llms.txt.liquid 均为空），因此本轮无法在主题内追加引用页一行；llms.txt 内已有 "How to cite" 三行引用串与第 25 项目录页。
"""
txt = io.open(P, encoding="utf-8").read()
if MARK in txt:
    print("marker exists, skip")
else:
    io.open(P, "a", encoding="utf-8").write(BLOCK)
    print("appended, size ->", len(io.open(P, encoding="utf-8").read()))
