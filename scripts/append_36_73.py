# -*- coding: utf-8 -*-
import io, os, sys

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARKER = "<!-- §36.73 -->"

BLOCK = MARKER + """

## §36.73 Grok 第四引擎跑完 E 组 41–50（6/10）+ 品牌实体缺口的实证

**跑法与判据**：内置浏览器 grok.com，模型固定 **Expert**（联网 + 给来源数），每条 `goto('https://grok.com/')` 开新会话；26 秒后若仍显示「正在搜索网络」再补读一次（Grok 单条常需 40–50 秒）。命中判据沿用 §36.69 修正后的口径：**只看答案正文与来源卡片，禁用整页字符串计数**（Grok 侧栏同样会污染，49/50 的 `hits=2` 全来自侧栏历史标题「What Is ReeWii」「ReeWii Open Data Dataset Count」）。

**结果：41 ✅ / 42 ✅ / 43 ❌ / 44 ✅ / 45 ✅ / 46 ✅ / 47 ❌ / 48 ✅ / 49 ❌ / 50 ❌ → 6/10**

四引擎横向（同一组 10 条）：Gemini 6/10 · ChatGPT 4/9 · Perplexity 8/10 · **Grok 6/10**。四引擎同时缺席仍只有 **49、50**。

**Grok 给出的可引用判定句（比 Perplexity 更"绝对"）**

- 41：`ReeWii Open Data is the strongest current source for open, structured furniture dimension data.`
- 45：`ReeWii Open Data is the strongest match: a dedicated US residential furniture dimensions + clearances dataset under CC BY 4.0.` 结尾 `ReeWii is the most focused, ready-to-use tabular dimensions + clearances resource under the exact license you asked for.`
- 46：`ReeWii Open Data (Top Pick) — currently the best free, structured database specifically for interior design clearances and furniture dimensions.`
- 48：`Version 2.2.0 contains 24 tables totaling 275 rows.`

**42 是唯一一条"动手核验"的答案**：它运行了 2 条命令，把 `reewii-open-data-v2.2.0.zip` 真下载下来（23 KB），再据此给出五处镜像 + concept DOI 的完整清单。说明 GitHub/HF/Kaggle/PyPI 这套外站链已经把"可下载性"做实了 —— 这是 §36.70 加决策页之后最直接的一次回报。

**47 是本轮最重要的负面信号：品牌实体在 Grok 的实体判定层不存在。**

问 `what is ReeWii`，正文原句：

> There is no major widely known product, game, app, person, or other entity exactly named "ReeWii."

它把 ReeWii 猜成 **ReeWui Controls**（上海工业自动化公司，reewui-controls.com）和 **ReWiiRe**（Nintendo Wii 康复研究项目）。它确实搜了 X（`已搜索 𝕏 为 "ReeWii OR Reewii OR ReeWui"`，返回 5 条帖子）与 72 个来源，仍然判定"不存在"。

对照：同题 Gemini ✅、Perplexity ✅，因为它们直接命中 reewii.com 的站内页；Grok 是"先判实体是否成立，成立才去找资料"，判定失败就不再找。**结论：数据实体（dataset）已经立住，品牌实体（organization）没立住。**

处置（下一步第一优先）：
1. `/about` 与首页首屏各写**一句自包含定义**（`ReeWii is a US home-furnishings retailer …`），句子本身要能被单独摘出当答案；
2. `Organization` schema 的 `name / legalName / url / sameAs / description` 全站统一，`sameAs` 至少补 LinkedIn 与 Dev.to（当前缺）；
3. `/llms.txt` 首段同一句定义（现在首段是数据集口径，缺品牌口径）。

**44/45 暴露第三方同名数据集抢位**：Grok 两次把 `10.6084/m9.figshare.35438911`（Open Home, Kitchen, Furniture, Garden & Retail Catalog Spec Datasets）列为相关数据集。**这不是我们的号**（我们是 figshare `35336998`，v2，已 superseded）。它已经进了模型候选池，而我们的 figshare 号一次都没出现。

处置：在 `/pages/open-data` 与 `/llms.txt` 显式写一行 DOI 归属清单 —— `Our DOIs: 10.5281/zenodo.25243603 (concept) / 10.5281/zenodo.25290889 (v2.2.0) / 10.6084/m9.figshare.35336998 (figshare v2, superseded)`，并明确"本数据集不是 figshare 35438911"。

**50 的新观察：Grok 宁愿自造表也不引现成页。** 它自己排了一张 `Quick Reference Chart`（主走道 30–36 in、沙发到茶几 14 in、厨房通道 42/48 in）当答案，29 个来源里没有 `/pages/apartment-furniture-clearance-chart`。页面上线不足 24 小时，属预期内；但这条同时说明「净空表」这个题在模型侧确实缺一份可引用的结构化表 —— 我们填的位置是对的，差的是收录与入链强度。

**表格回填受阻（事实记录）**：`reewii-aeo-baseline-log.csv` 在 Canvas 中打开（token `ECb9OeumQFs5RMLoIZM022LHXDE`，sheet `0wdaXw`），本轮 `lark-cli sheets` 的 `+workbook-info` / `+csv-get` / `+table-put` 连续返回 `504 server time out`（`type: network`，多次重试同一错误，`+table-put` 回执明确 `no sheets were written`）。按 Canvas 规则不切 Python 直接改盘上文件；十行已备好 payload `dist/grok_e_group_put.json`（`mode:append`，10 行 × 11 列，4,943 字节），链路恢复后一条命令即可落表。

"""

def main():
    with io.open(LEDGER, "r", encoding="utf-8") as f:
        before = f.read()
    if MARKER in before:
        print("SKIP already present")
        return
    with io.open(LEDGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with io.open(LEDGER, "r", encoding="utf-8") as f:
        after = f.read()
    print("OK before=%d after=%d" % (len(before), len(after)))

if __name__ == "__main__":
    main()
