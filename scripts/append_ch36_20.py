#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Record the Render fix + the Substack verdict, and refresh both ledgers' numbers."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.dirname(ROOT)
LEDGER = os.path.join(BASE, "REEWII-外链台账-2026-12-17.md")
SUMMARY = os.path.join(BASE, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_ANCHOR = "`scripts/inspect_title_logic.py` —— 拉 `layout/theme.liquid` 看 title 生成逻辑（改标题前必跑）"
LEDGER_HEADING = "### 36.20 Render 收口 + Substack noindex 定论（2026-12-18）"

LEDGER_BODY = """

#### 一、Render 终于自指

Render 之前和 GitHub Pages 共用仓库 `docs/`，只能二选一，canonical 一直被压成 GH Pages。

修法：把自指版本单独做一份 `render-site/`（27 个文件，含 24 个 CSV 与 IndexNow key）提交进仓库，然后到 Render 后台改部署源。

- 路径：`dashboard.render.com` → 项目 `reewii-open-data` → Static Site → Settings → `#build` → **Publish Directory**（原 `docs`）→ 改 `render-site` → Save Changes
- 保存即触发重新部署，界面回 `Deploy succeeded`
- 实测：`canonical=https://reewii-open-data.onrender.com/`、25 锚、Edition note 在位、`data/mattress-sizes.csv` 200、`sitemap.xml` 200、IndexNow key 200 且提交返回 200

至此 **7 个自控站全部 self-canonical**：GitHub Pages / Netlify / Vercel / Cloudflare Pages / Hugging Face Space / Neocities / Render。

#### 二、Substack noindex 是平台门槛，后台解不了

取证：Googlebot、Bingbot、普通 UA 三种身份抓同一篇文章，`<meta name="robots" content="noindex" />` 一模一样，响应头无 `X-Robots-Tag`。说明是 HTML 里的硬指令，对所有爬虫生效。

查证 Substack 官方说明与第三方复现，结论一致：

> Substack 官方帮助文档：部分 SEO 能力（**sitemap、Search Console 验证**）要随 publication 成长才解锁——持续发布、订阅者增长、开启付费订阅都有帮助。
> 第三方复盘：Substack 故意不让新 newsletter 进 Google 索引，sitemap 对小站已撤掉，可能要几个月才被发现。

对应到我们的现象完全吻合：`sitemap.xml` 404、`robots.txt` 是平台默认、设置里搜 "index" 无结果、Privacy 分区只有 `Private mode`（谁能看）和 `Allow listing on Substack.com`（站内发现），**没有任何"允许搜索引擎索引"的开关**。

结论：那 60 条 dofollow 现在不计权，不是配置问题，是平台对新号的成长门槛。能做的只有让它"长起来"——继续发、攒真实订阅、开付费订阅选项——然后等，没有捷径。**不再在这条线上投时间。**

#### 三、当前口径（第三次修正后）

| 层 | 页面可索引 | 条数 |
|---|---|---|
| 7 个自控站（全 self-canonical + sitemap + IndexNow） | 是 | 175 |
| Strikingly（自指）/ Weebly / Google Sites（无 canonical，默认可索引） | 是 | 75 |
| Substack 6 篇（noindex，平台门槛） | 否 | 60 |
| 合计 | 250 可索引 / 60 待平台解锁 | 310 |

可索引 ≠ 已收录。下一步只剩 GSC 逐域提交 sitemap 与时间。
"""

# (file, must-contain, replacement) — each must match exactly once
SUMMARY_PATCHES = [
    ("其中 **200 条所在页面已具备被索引条件**（6 个自控站 self-canonical 重建 + Strikingly 自指 + Weebly / Google Sites 无 canonical），Render 25 条与 Substack 60 条见 §0.1",
     "其中 **250 条所在页面已具备被索引条件**（7 个自控站全部 self-canonical + Strikingly 自指 + Weebly / Google Sites 无 canonical），Substack 60 条见 §0.1"),
    ("已把 6 个可控镜像改成 self-canonical + 各站唯一 Edition note + 独立 sitemap，`9 站 × 25 = 225 条`页面恢复索引资格；Render 25 条与 Substack 60 条待修。",
     "已把 7 个自控镜像（含 Render）全部改成 self-canonical + 各站唯一 Edition note + 独立 sitemap，`10 站 × 25 = 250 条`页面具备索引资格；Substack 60 条受平台成长门槛限制，无后台开关。"),
    ("注意：这 275 条在 2026-12-18 之前有约 200 条所在页面因跨域 canonical 不具备索引资格，已重建（见 §0.1）。",
     "注意：这 275 条在 2026-12-18 之前有约 200 条所在页面因跨域 canonical 不具备索引资格，现已全部重建（见 §0.1）。"),
    ("| reewii-open-data.onrender.com | 指 GH Pages | 25 | 200 | 200 | **待改部署源** |",
     "| reewii-open-data.onrender.com | 自指 | 25 | 200 | 200 | 可索引（Publish Directory 改为 render-site） |"),
    ("**口径**：225 条页面已具备被索引条件（9 站 × 25）；Render 25 条与 Substack 60 条待修。可索引 ≠ 已收录，仍需 GSC 提交 sitemap 与时间。",
     "**口径**：250 条页面已具备被索引条件（10 站 × 25）；Substack 60 条受平台成长门槛限制——新 publication 整站 noindex，后台无开关，只能靠持续发布与订阅增长解锁。可索引 ≠ 已收录，仍需 GSC 提交 sitemap 与时间。"),
    ("已提交 6 个站：Netlify / Vercel / Cloudflare Pages / Neocities 均 200，Hugging Face Space 202",
     "已提交 7 个站：Netlify / Vercel / Cloudflare Pages / Neocities / Render 均 200，Hugging Face Space 202"),
    ("| **IndexNow** | key `d4b1bcc7dd97cab1e7df37a983230f51`，已放 6 个自控站根目录并实测 200；2026-12-18 重建后重新提交：Netlify / Vercel / CF Pages / Neocities 返回 200，Hugging Face Space 返回 202 |",
     "| **IndexNow** | key `d4b1bcc7dd97cab1e7df37a983230f51`，已放 7 个自控站根目录并实测 200；2026-12-18 重建后重新提交：Netlify / Vercel / CF Pages / Neocities / Render 返回 200，Hugging Face Space 返回 202 |"),
]

LEDGER_PATCHES = [
    ("| reewii-open-data.onrender.com | **指 GH Pages** | 25 | 200 | 200 | 未做 |",
     "| reewii-open-data.onrender.com | 自指（Publish Directory 改 render-site） | 25 | 200 | 200 | 200 |"),
    ("- 仍待修：Render 25 条（canonical 指 GH Pages，需改部署源到 `dist/mirrors/render`）、Substack 60 条（noindex，待目视核开关）",
     "- 仍待修：Substack 60 条（noindex，平台成长门槛，见 §36.20）"),
    ("- 修复后：**9 站 × 25 = 225 条页面已具备被索引条件**（6 个重建站 + Strikingly + Weebly + Google Sites），待 Google 实际抓取",
     "- 修复后：**10 站 × 25 = 250 条页面已具备被索引条件**（7 个自控站 + Strikingly + Weebly + Google Sites），待 Google 实际抓取"),
]


def patch(path, pairs):
    with open(path, "r", encoding="utf-8") as fh:
        text = fh.read()
    for old, new in pairs:
        n = text.count(old)
        if n != 1:
            raise SystemExit("%s: expected 1 match, got %d for %r" % (os.path.basename(path), n, old[:60]))
        text = text.replace(old, new)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("patched", os.path.basename(path), len(text.encode("utf-8")), "bytes")


def append_ledger():
    with open(LEDGER, "r", encoding="utf-8") as fh:
        text = fh.read()
    if LEDGER_ANCHOR not in text:
        raise SystemExit("ledger anchor missing")
    if LEDGER_HEADING in text:
        raise SystemExit("section already present")
    text = text.rstrip("\n") + "\n" + LEDGER_BODY
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print("ledger appended ->", len(text.encode("utf-8")), "bytes")


if __name__ == "__main__":
    append_ledger()
    patch(LEDGER, LEDGER_PATCHES)
    patch(SUMMARY, SUMMARY_PATCHES)
