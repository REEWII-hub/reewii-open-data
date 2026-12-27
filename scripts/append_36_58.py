# -*- coding: utf-8 -*-
"""§36.58 — 导航瘦身实测后回滚 + SVG 重复度结论"""
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- §36.58 -->"
BLOCK = r"""

<!-- §36.58 -->
## §36.58 导航瘦身：改了、量了、回滚了（2026-12-20 夜）

### 做了什么

用户批准"导航瘦身"后，先定位代码：桌面面板与移动抽屉其实是同一个 `snippets/drawer-menu.liquid` 渲染两遍（`for link in menu_source.links` → `for childlink in link.links` → `for grandchildlink in childlink.links`）。于是给二级 12 条、三级 6 条加 `limit`，并为被截断的三级列表补一条 "All <父级> →" 链接。

### 量出来的结果（线上实测）

| 指标 | 改前 | 改后 |
|---|---|---|
| header 字符 | 876,027 | 864,940 |
| header 内 `<a>` | 747 | 736 |
| 指向 /collections 的链接 | 657 | 646 |

只减了 11 条、11 KB（-1.3%）。原因：**面板本身不大**——8 个面板（Furniture / Sofas / Bedding & Bath / Decor / Lighting / Kids / Appliances / Shop by Room）每个二级 7–27 条，三级多在 6 条以内，`limit` 根本咬不到。真正占量的是"479 个条目 × 两遍渲染 × 图片 srcset（每人 5 档）× 密集 class"，不是冗余列表。

### 回滚

按"主菜单已锁定、不擅自改用户 curation"的原则，把 `drawer-menu.liquid` 原样写回，读回与备份**逐字节一致**（23,196 字符），线上复核回到 header 876,027 / 747 链接 / 657 集合链接 / 0 Liquid error。备份：`dist\drawer_menu_before_slim.liquid`；试改版：`dist\drawer_menu_after_slim.liquid`。

### 结论与替代目标

导航瘦身要做到"659 → 150 链接"，只能砍掉约 90 个集合入口（每个面板只留 8–10 条、或整层砍掉三级），代价是这些集合失去全站入口——这是信息架构决策，收益（每页约 700 KB HTML，gzip 后约 90 KB）不足以抵消。

真正的重量问题在**内联 SVG**：`/collections/dressers` 有 761 个 `<svg>`、共 656,695 字符，但**只有 51 种形状**；若每种只渲染一次（sprite + `<use>`），可省 **583,667 字符（约 89%）**。重复最多的五个：

| 形状 | 出现次数 | 单个体积 |
|---|---|---|
| 星标（评分） | 128 | 886 |
| 下拉箭头 | 128 | 320 |
| 定位针 | 62 | 885 |
| 标尺 | 61 | 857 |
| 眼睛/护眼 | 60 | 766 |

这是页面性能问题（移动端首屏），改法是把图标片段换成 `<symbol>` + `<use>`，但要逐图标比对视觉（描边宽度、fill 继承），需人工过一眼再上，本轮没动。
"""
txt = io.open(P, encoding="utf-8").read()
if MARK in txt:
    print("marker exists, skip")
else:
    io.open(P, "a", encoding="utf-8").write(BLOCK)
    print("appended, chars ->", len(io.open(P, encoding="utf-8").read()))
