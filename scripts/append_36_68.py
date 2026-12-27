# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.68 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.68 llms.txt 补两页 + 顺手修掉 v1.0.0 旧引用串

**一、llms.txt 加两个新页。** 源在主题 `templates/agents.md.liquid`（19,375 → 20,474 字符）。两个新页不是数据表，所以不进「Open data」的 24 表清单，而是进 **Decision pages — one question, one answer** 段，作为第 4、5 条，写法沿用该段既有体例（先给答案、再给 row id）：

- 第 4 条 `/pages/apartment-furniture-clearance-chart`：两句结论——36 in 走道 / 24 in 侧身，10×10 ft 房间放 full（R15 余 18 in）、twin（R09 余 34 in），king 要 124 in 而只有 120 in（R13），queen 走 36 in 双侧要 132×116 in（R14）。
- 第 5 条 `/pages/ada-vs-design-guideline-clearance`：同一面墙差 12 in（403.5.1 的 36 对 R01 的 24）；惯例在端菜动线上更严（44 in 对 36 in），规范在高度上更严（36 in 台面高出 902.3 的 34 in 上限 2 in，B01 vs C06）。
- `How to cite` 段补一条：`> ReeWii. "Apartment Furniture Clearance Chart" (2026-12-20).`

线上核验 `/llms.txt`：20,241 字符时两条已出现，`apartment-furniture-clearance-chart` 计 2 次（条目 + 引用串）。

**二、顺手修掉的口径冲突（本轮真正值得记的一条）。** `How to cite` 段 5 条数据集引用串还停在 **`v1.0.0 (2026-12-15)`**，而同一个文件往下 30 行就写着「cite the concept DOI，今天是 catalogue release v2.3.0，data v2.2.0」。**同一份 llms.txt 里两个版本口径并存**，模型读到哪条全看它先看哪段——这是典型的自我矛盾型错误，比缺一条链接更伤。已统一为 `v2.2.0 (2026-12-20)`，并在段首加一句：`These are the current release strings. Older versions stay citable through their version DOI, and the concept DOI always resolves to the newest release.`

线上核验：`v1.0.0 (2026-12-15)` 残留 **0** 处，`v2.2.0 (2026-12-20)` **5** 处，段首说明 **1** 处，全文 20,395 字符。

**三、踩坑。** 第一次 patch 用字面量锚点 `> ReeWii. "ReeWii Mattress Size & Room Fit Dataset"` 去 assert，实测失败——资产里的引号与脚本里的引号不是同一码位。改用「按行定位含 `Mattress Size` 且以 `>` 开头的行」插入，一次通过。**以后改 ld/json/liquid 资产，一律按行或按字段定位，不要用带引号的整句做锚点。**

**四、改动清单（本轮全部只增不删，均留备份）。**
- `templates/agents.md.liquid`：19,375 → 20,474（加两页）→ 20,628（改引用串），线上 20,395（Liquid 渲染后长度与源不同）。
- 备份：`dist\agents_live_2026-12-20.liquid`（改前）、`dist\agents_before_gap_pages.liquid`、`dist\agents_after_gap_pages.liquid`、`dist\agents_after_cite_align.liquid`。
- 脚本：`scripts\patch_llms_gap_pages.py`、`align_llms_cite_version2.py`、`verify_llms_gap.py`、`verify_llms_cite.py`。
"""

io.open(P, "a", encoding="utf-8").write(BLOCK)
print("appended", len(BLOCK))
