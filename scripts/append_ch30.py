# -*- coding: utf-8 -*-
import os
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
before = os.path.getsize(p)
text = open(p, encoding="utf-8").read()
assert "违反会被删站" in text, "台账末尾与预期不符"

chunk = """

---

## 三十章 dev.to 第三篇上线（2026-12-18）

### 30.1 为什么先做这一条，而不是继续等 Neocities

Neocities 确认邮箱是硬门槛（API 403 + dashboard 强制跳确认页，两条路都堵）。dev.to 是现成账号、发布走 API、正文链接实测 dofollow、域权重高、全程无需任何验证，是当前**唯一可以立刻落地的高 DA dofollow**。执行顺序上先拿确定性收益。

### 30.2 发布记录

| 项 | 值 |
| --- | --- |
| 标题 | Your sofa fits the room. The door is a different calculation. |
| URL | `https://dev.to/reewii_open_data/your-sofa-fits-the-room-the-door-is-a-different-calculation-4k6m` |
| 文章 ID | `5301790` |
| tags | data / opensource / productivity / webdev |
| 发布方式 | `scripts/devto_publish_3.py` → `POST https://dev.to/api/articles`，STATUS **201** |
| 正文文件 | `scripts/devto-post-3.md` |

### 30.3 实测验收（curl 抓渲染页）

- `reewii.com` 出链 **3 条**，`rel` 均为 `noopener noreferrer`，**无 nofollow**：
  - `/pages/doorway-stair-clearance`
  - `/pages/bedroom-circulation`
  - `/pages/dining-table-sizes`
- 整页 `rel="...nofollow"` 计数 **0**。

顺带复核前两篇（此前台账只把 dev.to 记成 1 条）：
- `24-open-csvs-for-us-furniture-sizes-and-clearances-196m` → 1 条 dofollow
- `where-us-furniture-dimensions-actually-come-from-six-source-tiers-5df` → 1 条 dofollow

**dev.to 三篇合计 5 条 dofollow（另有个人主页 1 条）**，此前记 1 条，已并入总清单口径修正。

### 30.4 内容依据（不是编的，都有行号可查）

文章里的每个数字都能回指到数据集某一行，这是它能被引用而不是被当软文的原因：

| 论据 | 出处 |
| --- | --- |
| 三人沙发 84×36×32 过 30 in 门 → 通过宽 36、差额 -6、blocked | `doorway-stair-clearance.csv` 行 **D01** |
| 同一沙发过 32 in 门 → -4、blocked | 行 **D02** |
| 二人沙发 58×34×30 过 36 in 门 → +2、passes | 行 **D06** |
| Queen 床垫 60×10×12 卷起过 30 in 门 → +20、passes | 行 **D07** |
| Queen 床 60×80 + 两侧 36 + 脚部 36 → 需 132×116，12×10 ft 房余 12 / 40，绑定宽度 | `bedroom-circulation.csv` 行 **R03** |
| 32 in 净门洞 / 36 in 通行路线、IRC R311.2 / R311.6 / R311.7.1、门高 80 in | ADA 2010 Standards 305.3 与 IRC 条文，表内 `source_ref` 原文引用 |

### 30.5 后续可复用结论

dev.to 正文 dofollow，且**每篇文章的链接数由我们自己控制**（第三篇放 3 条，前两篇各 1 条）。这条渠道的边际成本几乎为零，但同域反复堆链接迟早被降权，节奏建议：**每篇只引 2–3 个最相关数据页，一个月不超过 2 篇**，下一篇可做 "rug size against bed and sofa" 或 "kitchen island aisle" 这类独立主题。
"""
open(p, "w", encoding="utf-8", newline="\n").write(text.rstrip() + chunk)
print("before", before, "after", os.path.getsize(p))
