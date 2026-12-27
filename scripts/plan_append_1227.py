# -*- utf-8 -*-
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-7天执行计划.md"
TXT = """

## D1 收尾（12/27）· 文章层 100% 收口 + 集合层零重复

| 项 | 结果 |
|---|---|
| 文章 summary | ✅ **604/604**（最后 72 篇用「句子累加到 120–155 字符、超长在逗号/词界截断收 `…`」重推） |
| 文章 FAQ 双份渲染 | ✅ **64 篇清零**：37 篇正文内联 FAQ 与 `custom.faq_json` 重复 → 摘掉正文段，只留元字段同源输出；27 篇只有内联段 → 解析成 `faq_json` 再摘正文 |
| 文章正文内嵌 JSON-LD | ✅ **27 篇**删掉重复的 BlogPosting / BreadcrumbList / FAQPage 脚本，线上实测 FAQPage 1 / Question 6 |
| 全站 `<title>` 换行 | ✅ 主题层修复（`layout/theme.liquid` title 块压成一行），线上 title 不再带 `\\n – ReeWii` |
| 文章「Sizing references」 | ✅ **604/604**（此前 162）：117 篇挂具体数据页 + 计算器，325 篇挂 open-data + 净空图 |
| 集合 FAQ 唯一性 | ✅ **1,008/1,008 两两不同**（重写前 11 组 53 个共用；重算 `dup groups 0`） |
| 集合 Quick answer | ✅ 缺 answer_block 的 12 个全部补齐（含 5,411 件的 sale 枢纽），全站 0 缺失 |
| new-in 描述 | ✅ 45 → 128 字符 |
| 商品 SEO 标题去重 | ⏳ 46,321 个商品里 15,140 个共用/缺失标题，正在按「变体属性优先」的规则生成草案 |

验收口径表补五行：

| 指标 | 目标 | 现状 |
|---|---|---|
| 文章 summary 覆盖 | 100% | ✅ 604/604 |
| 文章 FAQPage 重复 | 0 | ✅ 64 篇修完，抽验 2 篇各 1 个 FAQPage |
| 文章内链到数据层 | 100% 有 | ✅ 604/604 有 `rw-sizing-refs` |
| 集合 FAQ 共用 | 0 | ✅ 0 组（1,008/1,008 唯一） |
| 集合 Quick answer | 0 缺失 | ✅ 0（1,008/1,008 有） |

### 仍需你一句话的三件事（同上，未变）

1. 13 个集合标题带 " (2)"：合并/改名会动商品归属。
2. 商品 SEO 标题重复：本轮按「质量优先」自动改写可变体区分的部分，没有可读区分项（同款不同配置，约 1,600 个）的保持不动。
3. v2.5.0 三张新表 + 新 DOI：发布动作需你点头。
"""
with io.open(P, "a", encoding="utf-8") as f:
    f.write(TXT)
print("appended", len(TXT))
