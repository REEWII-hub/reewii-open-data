# -*- coding: utf-8 -*-
import io, os, sys

PATH = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.61 -->"

BLOCK = MARK + r"""
## §36.61 陈旧 DOI 治理：站内三处 + Zenodo/figshare 两条旧记录（已全部生效）

**问题（实测起因）**：Gemini 在 E 组 5 条提问里 4 条把 `10.5281/zenodo.25243604` 当主 DOI，并把「24 表 / 275 行」贴在它身上——数字赢了，标识符没赢。查证结果：

| 标识符 | 实际指向 | 状态 |
|---|---|---|
| `10.5281/zenodo.25243603` | 重定向到 `/records/25290889` | **concept DOI**，永远指向最新（v2.2.0，24 表 275 行）|
| `10.5281/zenodo.25290889` | v2.2.0 记录本身 | 版本 DOI，可用 |
| `10.5281/zenodo.25243604` | v2.0.0 记录，页面有 “newer version” 横幅 | **版本 DOI，16 表 170 行，已作废** |
| `10.6084/m9.figshare.35336998` | figshare 16 表早期快照 | 同 16 表，不应代表 24 表 |

**站内三处改动（Shopify Admin API `2026-10`，已上线并读回）**：
1. `templates/agents.md.liquid`（同时驱动 `/llms.txt` 与 `/agents.md`）：原 `### Permanent identifiers` 段改为 `### Which DOI to cite (permanent identifiers)`，首句直接给「cite the concept DOI 10.5281/zenodo.25243603」，后接四版本表（v1.0.0 4表/54行 无DOI；v2.0.0 16表/170行 = 25243604 **superseded**；v2.2.0 24表/275行 = 25290889 + concept；v2.3.0 24表/275行 仅文档），并明写 figshare 35336998 是 16 表旧快照不要引。18,634 → 19,330 字符。
2. cite 页 `cite-reewii-open-data`（`gid://shopify/Page/173672923430`）：在 `<h2>Cite this page in one line</h2>` 前插入 `<h2>Which DOI should I cite?</h2>` + 三段说明 + 版本表；Permanent identifiers 表里 Zenodo 行由「Later version DOIs: 25290889, 25243604」改为「Concept DOI… 版本 DOI 25290889… 25243604 已 superseded（16 表）」。18,224 → 19,657 字符。
3. changelog 页 `open-data-changelog`（`gid://shopify/Page/173673316646`）：同一句「Later version DOIs」改为「v2.0.0 已作废（16 表 170 行）」。7,306 → 7,431 字符。

线上核验：`/llms.txt` 19,097 字符且新段完整；cite 页渲染出「Which DOI should I cite?」、旧串消失、`superseded` 出现；changelog 页同样。

**Zenodo 25243604（元数据就地改，无新版本）**：
- 依据 Zenodo 官方 FAQ `/help/versioning` 原文：「you can continue to edit the metadata of your upload without creating a new version… only create a new version if you want to update the files」。
- 操作：`/uploads/25243604` 编辑页 → 描述编辑器 HugeRTE 的 Source code 弹窗 → 新段落插到 HTML 最前（保留原表格与全文），标题改为 `… (v2.0.0) — superseded by v2.2.0`。
- 结果复核：仍 `Version 2.0.0`、DOI 仍 25243604、Versions 仅 2 条（未生成 v2.0.1）、“newer version” 横幅仍在，标题已生效。

**figshare 35336998（编辑 → 触发新版本 → 发布，已生效）**：
- 现象：`/account/items/35336998/edit` 改完标题与描述、点 Save changes 提示「Item changes saved successfully.」，但页面同时提示「The changes you made will create a new version.」，公开页仍显示旧标题。
- 收敛动作：点 Publish item → 确认弹窗（CC BY 4.0、公开页即时可见、24 小时内进搜索）→ 发布，回执「Item was successfully published.」。
- 结果：公开页 `https://doi.org/10.6084/m9.figshare.35336998` 标题为 `… (16 tables, CC BY 4.0) — superseded by v2.2.0 (24 tables)`，描述首段以「SUPERSEDED — 16 tables only.」开头并给出 concept DOI / v2.2.0 DOI / 「不要用本记录 DOI 代表 24 表」，页面出现 **Version 2** 按钮；base DOI 未变（仍是 35336998，默认解析到最新版）。
- 与 Zenodo 的差别：figshare 对已发布条目的元数据编辑**会**生成新版本（Zenodo 不会），因此 figshare 现在有 v1/v2 两版、内容仍是同一份 16 表 zip（`reewii-open-data-v2.0.0.zip`，31.28 KB），不影响「16 表快照」这一定位。

**备份与可复跑脚本**：
- 站内改前/改后：`dist\agents_live_before_doi_v2.liquid`、`dist\agents_after_doi_v2.liquid`、`dist\cite_page_body_before_doi_v2.html`、`dist\changelog_body_before_doi_v2.html`。
- 脚本：`scripts\apply_doi_authority_v2.py`（三处一次改）、`scripts\patch_changelog_doi_v2.py`（按 handle 精确定位）、`scripts\verify_doi_v2.py`（线上核验）、`scripts\pull_for_doi_v2.py`（取 token + 拉原文）。

**仍开放**：最新 v2.2.0 记录里是否补一句「supersedes 25243604」（Zenodo 已确认元数据编辑不产生新版本，风险为零）；figshare 新版本是否要同步进 `Dataset.sameAs`（现只列 base DOI）。
"""

def main():
    with io.open(PATH, "r", encoding="utf-8") as f:
        s = f.read()
    if MARK in s:
        print("SKIP: marker exists")
        return
    if not s.endswith("\n"):
        s += "\n"
    s = s + "\n" + BLOCK
    with io.open(PATH, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("OK appended, size =", len(s))

main()
