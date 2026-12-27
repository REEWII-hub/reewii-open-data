#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Append section 36.18 (indexability audit + mirror rebuild) to the backlink ledger."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(os.path.dirname(ROOT), "REEWII-外链台账-2026-12-17.md")

ANCHOR = "循环变量一律换名（本轮用了 `ln3/ln4/ln5/ln6`、`p4v/p5v/p6v` 这套）。"
HEADING = "### 36.18 收录体检：两个硬伤与镜像层重建（2026-12-18）"

BODY = """

**背景**：11 站 + Substack 6 篇全部上线后，做了一次「页面到底能不能进索引」的体检（`scripts/check_indexability.py`，走 7890 代理，逐页取 HTML 原文）。结论比链接数量重要得多。

#### 一、硬伤 A：Substack 整站 noindex

6 篇文章页 + publication 首页的 `<head>` 里都有一条：

```
<meta name="robots" content="noindex" />
```

页面本身 200、正文完整、dofollow 链接 25/7 条一条不少，但明确告诉 Google 不要收录。不收录的页面，链接基本不计权重。附带取证：`https://reewiiin.substack.com/sitemap.xml` 返回 404，`robots.txt` 200 且是平台默认（未 Disallow 文章路径）。

查证平台机制（indexernow 的 Substack 集成说明）：**Substack 没有单篇 noindex 开关，只有 publication 级的一个搜索可见性设置，且无 head 模板权限**。在 `/publish/settings` 里搜 "index" 返回 `No results for "index"`，能碰到的只有 Privacy 分区的 `Private mode` 与 `Allow listing on Substack.com` 两个开关，无障碍树读不出开关状态（`Toggle setting` 的 Value 为空），需目视确认。**待办：设备恢复后目视核这两个开关。**

#### 二、硬伤 B：8 个镜像站跨域 canonical

除 Strikingly（自指）、Weebly 与 Google Sites（无 canonical）之外，其余 8 站的页面里都写着：

```html
<link rel="canonical" href="https://reewii.com/pages/open-data">
```

等于主动声明「我是 reewii.com 那页的副本」。Google 会只索引 reewii.com，镜像页不进索引，镜像上的 25 条 dofollow 同样不传权。另外 6 个站没有可用 sitemap（404 或空索引）。

#### 三、修复动作：镜像层重建（self-canonical + 差异化 + sitemap）

新增 `scripts/differentiate_mirrors.py`：从 `docs/index.html` 生成 7 个平台变体，每份做三件事——

1. `canonical` 与 `og:url` 改成**该站自身 URL**（self-canonical，可被索引）
2. `<header>` 末尾插入一段**各站唯一的 Edition note**（60–80 词纯 ASCII 英文，讲这个副本为什么存在、和主站差在哪），避免 11 页字节级雷同
3. 生成 `sitemap.xml`（单 URL + lastmod 2026-12-18）与 `robots.txt`（`Allow: /` + `Sitemap:` 指向自己）

新增 `scripts/deploy_variants.py`（netlify / vercel / neocities / hf 四平台直传，CF Pages 走 `npx wrangler@3 pages deploy`）。部署前把 `docs/data` 的 24 个 CSV 复制进每个变体，否则表格点开是空的。

#### 四、逐站实测（部署后 curl 原文取 canonical 与锚点）

| 站 | canonical | 锚点 | sitemap | data/CSV | IndexNow |
|---|---|---|---|---|---|
| reewii-hub.github.io/reewii-open-data | 自指 | 25 | 200 | 200 | 根域无 key，跳过 |
| reewii-open-data-explorer.netlify.app | 自指 | 25 | 200 | 200 | 200 |
| reewii-open-data-explorer.vercel.app | 自指 | 25 | 200 | 200 | 200 |
| reewii-open-data.pages.dev | 自指 | 25 | 200 | 200 | 200 |
| reewii-open-data.neocities.org | 自指 | 25 | 200 | 200 | 200 |
| reewii-reewii-open-data-explorer.static.hf.space | 自指 | 25 | 200 | 200 | 202 |
| reewii-open-data.onrender.com | **指 GH Pages** | 25 | 200 | 200 | 未做 |
| reewii-open-data.weebly.com | 无（默认可索引） | 25 | urls=6 | 200 | 域根无权限 |
| reewii-open-data.mystrikingly.com | 自指 | 25 | urls=7 | 200 | 域根无权限 |
| sites.google.com/view/reewii-open-data | 无（默认可索引） | 25 | 不提供 | 200 | 平台不支持 |

**顺手修掉一个线上缺陷**：Neocities 之前从没上传过 `data/`，`/data/mattress-sizes.csv` 一直是 404 —— 也就是说那页的表格点开全是空的，页面上 25 条链接指向一个加载不出数据的壳。本轮补齐 24 个 CSV，实测 200。

#### 五、口径修正

- 修复前：账面 310 条，其中约 200 条所在页面因跨域 canonical 不索引，60 条所在页面 noindex → **实际可能传权接近 0**
- 修复后：**9 站 × 25 = 225 条页面已具备被索引条件**（6 个重建站 + Strikingly + Weebly + Google Sites），待 Google 实际抓取
- 仍待修：Render 25 条（canonical 指 GH Pages，需改部署源到 `dist/mirrors/render`）、Substack 60 条（noindex，待目视核开关）

#### 六、遗留与下一步

1. **Render**：它从仓库 `docs/` 自动部署，与 GH Pages 共用一份文件，所以现在 canonical 指 GH Pages。要彻底解决需在 Render 后台把 publish directory 改成仓库里的变体目录（或另开分支），属浏览器活。
2. **Substack**：目视核 `Private mode` / `Allow listing on Substack.com`；若两者都正常，说明是新号平台性 noindex，只能等（或转投可自控 robots 的高 DA 站）。
3. **GSC**：6 个站的 sitemap 已就位，可在 Google Search Console 逐域提交 sitemap 加速收录（需登录）。
4. **不要再往镜像层加站**：11 个同内容站的边际收益已经很低，继续加只会放大「站点网络」的味道。后续权重应投向内容唯一的第三方平台。
"""


def main():
    if not os.path.exists(LEDGER):
        raise SystemExit("ledger not found: " + LEDGER)
    with open(LEDGER, "r", encoding="utf-8") as fh:
        text = fh.read()
    if ANCHOR not in text:
        raise SystemExit("anchor text missing - ledger changed, aborting")
    if HEADING in text:
        raise SystemExit("section 36.18 already present, aborting")
    new = text.rstrip("\n") + "\n" + BODY
    with open(LEDGER, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(new)
    print("appended, bytes:", len(new.encode("utf-8")))


if __name__ == "__main__":
    main()
