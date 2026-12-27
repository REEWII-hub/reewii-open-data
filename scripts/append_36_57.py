# -*- coding: utf-8 -*-
"""§36.57 — Zenodo 记录核对 + 引用页 FAQ"""
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.57 -->"
BLOCK = r"""

<!-- §36.57 -->
## §36.57 Zenodo 记录当面核对 + 引用页 FAQ（2026-12-20 夜）

### Zenodo 记录状态（浏览器内实测，非 API）

打开 `zenodo.org/records/25243603` 时，Zenodo 自动 301 到 **`/records/25290889`**——即 25243603 是概念 DOI，**始终解析到最新版本**；最新版本 DOI 是 `10.5281/zenodo.25290889`。

记录页要素：标题 "ReeWii Open Data: 24 US furniture sizing and clearance datasets (v2.2.0)"、Published December 15, 2026、Version 2.2.0、Dataset、Open（公开）、作者 ReeWii；描述里带 24 张表的清单（序号/名称/行数/文件名），第 1–20 行当场见到，行数与站点一致（Furniture Clearance & Dimension 23、Mattress 9、Sofa 10、TV 8、Kitchen Island 10、Desk & Chair 8、Bookshelf 10、Curtain Rod 9、Dresser 8、Nightstand 9、Sideboard 8、Wall Art 10、Doorway/Stair 12、Bar Stool 13、Bedroom Circulation 15、Bathroom Vanity 10）。

**结论：不需要补发版本。** GitHub 的 v2.3.0 与 Zenodo 的 v2.2.0 数据完全一致（24 表、275 行），2.3.0 只加了静态 explorer 与字段文档；站点引用概念 DOI 25243603，解析到最新版，语义正确。站点 changelog 已把"DOI 存款版 = 2.2.0、bundle = 2.3.0、单数据集 = 1.0.0"三者的关系写明。

### 引用页补 FAQ（5 条 + FAQPage）

`/pages/cite-reewii-open-data` 在 "Permanent identifiers" 之前插入 5 条问答：能否商用（CC BY 4.0，署名+回链）、必须引 DOI 还是 URL 够（长期引用用 DOI）、数字之后被更正怎么办（行号不变、按版本可查）、能否只引一个数（可以，带行号最好）、clearance 是法规还是经验值（行内有 code / editorial 标签，不得把编辑性常数说成法规）。

同时输出 FAQPage 结构化数据（`@id` = 页面 #faq，inLanguage en-US，mainEntity 5 条）。线上复核：页面 200、4 个 ld+json 块、FAQPage 用 PowerShell `ConvertFrom-Json` 解析通过、mainEntity 计数 5。

### 备注

核对过程中 Chrome（Brand ReeWii 配置档）窗口被关闭，绑定失效；后续若要在 Zenodo 上做写操作（发新版本、改元数据）需重新开该配置档。
"""
txt = io.open(P, encoding="utf-8").read()
if MARK in txt:
    print("marker exists, skip")
else:
    io.open(P, "a", encoding="utf-8").write(BLOCK)
    print("appended, chars ->", len(io.open(P, encoding="utf-8").read()))
