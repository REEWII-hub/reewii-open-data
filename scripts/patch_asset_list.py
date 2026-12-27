# -*- coding: utf-8 -*-
import io, os

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\SEO-GEO-网站与外链资产总清单-2026-12-18.md"
t = io.open(P, encoding="utf-8").read()

reps = [
("| 自控镜像（HTML 自持） | 3 | 3 | **75 条**，分布 24 个落地页 |",
 "| 自控镜像（HTML 自持） | 3 | 3 | **75 条**，分布 24 个落地页 |\n| 自控镜像（文档平台） | 2（Read the Docs、GitBook） | 2 | **48 条**（各 24 页 × 1 条 dofollow） |"),

("| **合计** | **24 个平台** | **21 个已上线** | **76 条 dofollow** |",
 "| **合计** | **26 个平台** | **23 个已上线** | **124 条 dofollow** |"),

("结论一句话：**真正能传权的是那 3 个自控镜像站（75 条）+ dev.to 档案（1 条）；",
 "结论一句话：**真正能传权的是 3 个自控镜像站（75 条）+ 2 个文档平台（RTD 24 条 + GitBook 24 条）+ dev.to 档案（1 条）；"),

("| 实体一致性 | Organization `sameAs` 6 → 7（补 figshare）→ **15 条**（GitHub Pages / HF Space / ORCID / Gist / F6S / Netlify 等）；Dataset `sameAs` 4 → 5 | 线上实测 15 条命中 |",
 "| 实体一致性 | Organization `sameAs` 6 → 7（补 figshare）→ 15 条 → **23 条**（补 RTD、GitBook、Crunchbase、Wikidata 双条目、Render、Vercel、pages.dev 等）；Dataset `sameAs` 4 → 5 | 线上实测 23 条命中 |"),

("合计 **75 条 dofollow，分布到 24 个不同落地页**（不是 75 条都指首页，这点决定它有效）。\n三站均已提交 IndexNow（Netlify、GitHub Pages 各 202）。",
 """合计 **75 条 dofollow，分布到 24 个不同落地页**（不是 75 条都指首页，这点决定它有效）。
三站均已提交 IndexNow（Netlify、GitHub Pages 各 202）。

**同层新增：两个文档平台镜像（各 24 页，每页 1 条 dofollow 指向对应数据集页）**

| # | 平台 | 公开 URL | 做法 | reewii.com dofollow | 状态 |
|---|---|---|---|---|---|
| 4 | **Read the Docs** | `https://reewii-data-reference.readthedocs.io/en/latest/` | 新项目 `reewii-data-reference` + mkdocs 导入，内页是目录式 URL（`/mattress-sizes/`） | **24**（sitemap 25 条 loc） | ✅ 24 内页全 200 |
| 5 | **GitBook** | `https://reewii.gitbook.io/reewii-docs` | 组织 ReeWii / 站点 ReeWii Docs，zip 文件导入 24 页 + README，section 设 home | **24**（sitemap 26 条 loc，`rel` 全空 = dofollow） | ✅ 24 页全 200 |

两个平台均为每页 1 条正文链接（GitBook 里第二处 "CSV download and the rest of the collection" 那行被渲染成纯文本，未自动转链接，故为 1 条/页）。"""),
]

for old, new in reps:
    if old in t:
        t = t.replace(old, new, 1)
        print("ok:", old[:36].replace("\n", " "))
    else:
        print("MISS:", old[:60].replace("\n", " "))

io.open(P, "w", encoding="utf-8", newline="\n").write(t)
print("size:", os.path.getsize(P))
