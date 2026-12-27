# -*- coding: utf-8 -*-
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

SECTION = """

---

## 第二十七章 2026-12-18 第六轮（GitBook 存活确认 + 收录入口打通）

### 27.1 GitBook 试用到期的真实风险（已解决）

GitBook 官方计费文档写明：**unlimited basic sites for free**，免费额度本身就允许发布站点，付费只针对自定义域名与高级定制（Customize 的高级项、AI Assistant 等）。免费档保留 gitbook.io 子域、无限页面浏览、内置 SEO、Git Sync、MCP server 与 LLM 优化输出，限制是 1 个成员。

结论：14 天 ULTIMATE 试用到期后，`https://reewii.gitbook.io/reewii-docs` 与 24 个 dofollow 页面**不会失效**，只是失去 AI Assistant / Style guide / Content gaps 这类 Ultimate 功能。sameAs 里那条不需要动。

> 口径来源：gitbook.com/docs 计费 FAQ「Do I have to pay to publish a site?」。第三方对比文（happysupport / eesel / docsio，均为 2026 年）与官方一致。

### 27.2 GitBook 给 AI 的现成产物（GEO 资产，已核验）

| 产物 | 地址 | 实测 |
|---|---|---|
| llms.txt | `https://reewii.gitbook.io/reewii-docs/llms.txt` | 3,571 字节，列 25 个页面的 `.md` 链接 + MCP server 地址 + agentic ask 接口说明 |
| 页面 .md 版 | `https://reewii.gitbook.io/reewii-docs/<slug>.md` | 每页 2,949 字节左右，**两处 reewii.com 均为尖括号 autolink**（`<https://reewii.com/pages/...>`） |
| MCP server | `https://reewii.gitbook.io/reewii-docs/~gitbook/mcp` | 平台自动生成，可在 llms.txt 中看到 |

要点：HTML 渲染版每页只有 1 条真超链接（第二处 "CSV download and the rest of the collection" 被渲染成纯文本段落），但 **`.md` 版是 2 条可点击链接**。AI 抓取器读 `.md` 时拿到的是 2 条，人类浏览器看到 1 条。

### 27.3 修正一个此前的判断：不要为了 24→48 去逐页补链接

原计划把每页第二处裸 URL 改成 Markdown 链接，把 dofollow 从 24 条做到 48 条。复核后判定**价值低、不值得做**：第二条链接在 24 个页面上**全部指向同一个** `https://reewii.com/pages/open-data`（总目录），而这 24 次重复已经在同一域名（gitbook.io）内，既不带来新域权重，目标页也已被 3 个静态镜像站各自覆盖。留 24 条即可。

真正能加权的仍是**新域名**，不是同域重复。

### 27.4 收录入口打通（本轮实事）

此前 3 个静态镜像站当时都提交过 IndexNow（返回 202），但 RTD 与 GitBook 无法在域根放 key 文件，IndexNow 这条路对文档平台走不通。改走「用已有高权重页把爬虫引过去」：

- 改 `reewii.com/pages/open-data` 的 `id="mirrors"` 区块（"Where else you can get it"），在列表末尾追加两条真实 `<a>`：
  - `https://reewii-data-reference.readthedocs.io/en/latest/` — Read the Docs - browsable documentation
  - `https://reewii.gitbook.io/reewii-docs` — GitBook - browsable documentation
- 顺带修正该段文案：原文 "Same files, same row ids, four places." 与现状不符（实际 8 条），改为 "Same files, same row ids, wherever you open them."
- 实现：`scripts/add_docs_mirrors_to_open_data.py`（备份 `dist/shopify-backup/page-open-data.html.bak`）。PUT 时读响应触发 `IncompleteRead`，但写入实际成功——核验后页面 50,390 → 50,949 字节。
- 线上复核（约 25 秒后）：`/pages/open-data` 里 `reewii-data-reference.readthedocs.io` 出现 2 次、`reewii.gitbook.io` 出现 2 次，文案已是新版。

### 27.5 遗留与判断

- GitBook 里那个空的 `ReeWii Open Data`（Draft）section 与 `Git Sync Pending` 残留：都是 Draft/Pending 状态、对外不可见，删除无收益且有误操作风险，**本轮不动**。
- 下一步增量应来自**新域名**（新的高 DA 平台），不是继续在 gitbook.io / readthedocs.io 上加链接。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="\n") as f:
    f.write(SECTION)

print("appended:", len(SECTION.encode("utf-8")), "bytes | new size:", os.path.getsize(LEDGER))
