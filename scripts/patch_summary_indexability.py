#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Update the master asset list with the 2026-12-18 indexability findings.

Replaces the old (wrong) "keep the cross-domain canonical, self-canonical
would trigger duplicate-content penalties" judgement, adds the 0.1 audit
table, and refreshes the IndexNow coverage line.
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOC = os.path.join(os.path.dirname(ROOT), "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

# 1-based line number -> (must-contain substring, replacement line)
PATCHES = {
    13: (
        "自控镜像（HTML 自持）",
        "| 自控镜像（HTML 自持） | 11 | 11 | **275 条**主口径（11 站 × 25 条）+ Substack 五篇主题文 35 条 = 实际 **310 条**，分布 24 个表落地页 + 1 个总目录页。其中 **200 条所在页面已具备被索引条件**（6 个自控站 self-canonical 重建 + Strikingly 自指 + Weebly / Google Sites 无 canonical），Render 25 条与 Substack 60 条见 §0.1 |",
    ),
    19: (
        "技术提交",
        "| 技术提交 | IndexNow（Bing） | 已提交 6 个站：Netlify / Vercel / Cloudflare Pages / Neocities 均 200，Hugging Face Space 202 | — |",
    ),
    20: (
        "合计",
        "| **合计** | **32 个平台** | **29 个已上线** | **303 条 dofollow**（其中所在页面已具备索引条件约 **250 条**，口径见 §0.1） |",
    ),
    22: (
        "结论一句话",
        "结论一句话：**链接传不传权，第一步看页面本身能不能被索引。** 2026-12-18 体检发现两条硬伤——8 个镜像站的 canonical 全指向 `reewii.com/pages/open-data`（等于自我声明是副本）、Substack 六篇整站 `noindex`。已把 6 个可控镜像改成 self-canonical + 各站唯一 Edition note + 独立 sitemap，`9 站 × 25 = 225 条`页面恢复索引资格；Render 25 条与 Substack 60 条待修。文档平台（RTD 24 + GitBook 24）与 dev.to 5 条维持原判断。",
    ),
    24: (
        "统计纠偏",
        "> **结论修订（2026-12-18，推翻本条原判断）**：此前写的是「保持 canonical 指向 reewii.com 不动，改自引用反而会招重复内容判定」。这个判断错了。跨域 canonical 的直接后果是镜像页不进索引，而**不进索引的页面上的出链几乎不传权**——275 条里约 200 条等于白挂。正确解法是 self-canonical + 每站一段唯一的 Edition note（60–80 词，讲清这个副本为什么存在、和主站差在哪）+ 各自 sitemap：既让页面进索引，又用差异段落压住重复内容判定。已重建 6 站并逐站实测（台账 §36.18）。",
    ),
    78: (
        "合计 **275 条",
        "合计 **275 条 dofollow，分布到 24 个表落地页 + 1 个总目录页**（不是 275 条都指首页，这点决定它有效）。注意：这 275 条在 2026-12-18 之前有约 200 条所在页面因跨域 canonical 不具备索引资格，已重建（见 §0.1）。",
    ),
    79: (
        "Substack 另发五篇",
        "Substack 另发五篇分主题短文（卧室 / 客厅 / 餐厅 / 厨房 / 卫浴，每篇 6 表 + 总目录 = 各 +7 条 dofollow），该站累计 **60 条 / 6 篇**，全站实际 **310 条**；24 张表在 Substack 内已被复访 2-3 次，属自然分发密度，不再加发。**但该站 6 篇文章页与 publication 首页的 `<meta name=\"robots\">` 均为 `noindex`，在平台解除之前这 60 条不计权。**",
    ),
    80: (
        "IndexNow 覆盖",
        "IndexNow 覆盖（2026-12-18 重建后复核）：Netlify 200、Vercel 200、Cloudflare Pages 200、Neocities 200、Hugging Face Space 202，key 文件在 5 个站根路径均实测 200。GitHub Pages 站点落在 `reewii-hub.github.io/reewii-open-data/` 子路径、key 必须在根域，无权限，跳过。Weebly、Strikingly、Google Sites、Substack 这类免费建站平台同样不给域根放 key，与 RTD / GitBook 一致。",
    ),
    150: (
        "IndexNow",
        "| **IndexNow** | key `d4b1bcc7dd97cab1e7df37a983230f51`，已放 6 个自控站根目录并实测 200；2026-12-18 重建后重新提交：Netlify / Vercel / CF Pages / Neocities 返回 200，Hugging Face Space 返回 202 |",
    ),
}

AUDIT_BLOCK = """
### 0.1 可索引性体检（2026-12-18）

体检方法：`scripts/check_indexability.py` 逐页取 HTML 原文，抽 `meta robots` / `canonical` / `reewii.com` 锚点数 / `nofollow` / sitemap 状态。

**两条硬伤**

| 问题 | 范围 | 后果 |
|---|---|---|
| 跨域 canonical：`<link rel="canonical" href="https://reewii.com/pages/open-data">` | 8 个镜像站 | 镜像页被判定为 reewii.com 的副本，不进索引，页内 25 条链接基本不传权 |
| `<meta name="robots" content="noindex" />` | Substack 6 篇文章 + publication 首页 | 60 条 dofollow 全部不计权；平台无单篇开关、无 head 模板权限 |

**修复后逐站实测**

| 站 | canonical | 锚点 | sitemap | data/CSV | 结论 |
|---|---|---|---|---|---|
| reewii-hub.github.io/reewii-open-data | 自指 | 25 | 200 | 200 | 可索引 |
| reewii-open-data-explorer.netlify.app | 自指 | 25 | 200 | 200 | 可索引 |
| reewii-open-data-explorer.vercel.app | 自指 | 25 | 200 | 200 | 可索引 |
| reewii-open-data.pages.dev | 自指 | 25 | 200 | 200 | 可索引 |
| reewii-open-data.neocities.org | 自指 | 25 | 200 | 200 | 可索引（顺手修掉 CSV 一直 404） |
| reewii-reewii-open-data-explorer.static.hf.space | 自指 | 25 | 200 | 200 | 可索引 |
| reewii-open-data.onrender.com | 指 GH Pages | 25 | 200 | 200 | **待改部署源** |
| reewii-open-data.weebly.com | 无（默认可索引） | 25 | urls=6 | 200 | 可索引 |
| reewii-open-data.mystrikingly.com | 自指 | 25 | urls=7 | 200 | 可索引 |
| sites.google.com/view/reewii-open-data | 无（默认可索引） | 25 | 平台不提供 | 200 | 可索引 |
| reewiiin.substack.com（6 篇） | 正常 | 25 + 7×5 | 404 | — | **noindex，待解除** |

**口径**：225 条页面已具备被索引条件（9 站 × 25）；Render 25 条与 Substack 60 条待修。可索引 ≠ 已收录，仍需 GSC 提交 sitemap 与时间。

**方法沉淀**：`scripts/differentiate_mirrors.py`（生成 7 个平台变体：self-canonical + 唯一 Edition note + sitemap + robots）、`scripts/deploy_variants.py`（netlify / vercel / neocities / hf 直传，CF Pages 走 `npx wrangler@3 pages deploy`）。部署前务必把 `docs/data` 的 24 个 CSV 一并复制进变体目录。

"""


def main():
    with open(DOC, "r", encoding="utf-8") as fh:
        lines = fh.read().split("\n")

    for lineno, (must, repl) in PATCHES.items():
        idx = lineno - 1
        if idx >= len(lines):
            raise SystemExit("line %d out of range" % lineno)
        if must not in lines[idx]:
            raise SystemExit("line %d does not contain %r -> %r" % (lineno, must, lines[idx][:80]))
        lines[idx] = repl

    # insert the audit block right before the first '---' separator (after the 0. overview table)
    insert_at = None
    for i, ln in enumerate(lines[:60]):
        if ln.strip() == "---" and i > 20:
            insert_at = i
            break
    if insert_at is None:
        raise SystemExit("could not locate overview separator")
    if "### 0.1 可索引性体检" in "\n".join(lines):
        raise SystemExit("audit block already present, aborting")
    lines[insert_at:insert_at] = AUDIT_BLOCK.split("\n")

    out = "\n".join(lines)
    with open(DOC, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(out)
    print("patched, bytes:", len(out.encode("utf-8")), "lines:", len(lines))


if __name__ == "__main__":
    main()
