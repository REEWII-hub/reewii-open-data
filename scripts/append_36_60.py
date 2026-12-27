# -*- coding: utf-8 -*-
"""Append section 36.60 (svg sprite) to the backlink ledger, idempotent."""
import io, os, re
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- S36.60 -->"
BLOCK = r"""
<!-- S36.60 -->
## §36.60 内联 SVG sprite 减重（已上线，实测生效）

**问题**：集合页 `/collections/dressers` 有 761 个内联 `<svg>`、共 656,695 字符，但只有 51 种唯一形状。星标 128 次 ×886 字符、下拉箭头 128×320、定位针 62×885、标尺 61×857、眼睛 60×766、勾选 60×294。同样的 path 被重复输出几百遍，白占 HTML。

**做法**：把 6 个最高频图标抽成 `<symbol>`，全站只渲一次，其余位置改成 `<use href="#...">`。
- 新增 `snippets/rw-icon-sprite.liquid`（3,845 字符，6 个 symbol：`rw-i-star` / `rw-i-caret` / `rw-i-pin` / `rw-i-check` / `rw-i-ruler` / `rw-i-eye`），`layout/theme.liquid` 在 `<body>` 之后 render 一次。
- `snippets/icon-all.liquid`：`icon-caret` / `icon-location` / `icon-check-compare` / `icon-product-comparison` / `icon-quickview` 五个分支改为 `<use>`（83,891 → 81,353 字符）。
- `snippets/icon-review.liquid`：10 个 `icon_fill_1..5` / `icon_empty_1..5` 分支的重复星标改为 `rw_star_n` + `rw_star_fill` 两个变量，`endcase` 之后统一循环渲染 `<use>`（28,556 → 4,359 字符，−24,197）。

**踩坑（已修）**：
1. 生成脚本里 sprite 串用 `%` 格式化，会被正文中的 “100%” 打断（`TypeError: %c requires int or char`）→ 改 `str.replace`。
2. 渲染器最初放在 `{%- endcase -%}` 之前，Liquid 会把这段算进最后一个 `when` 分支，星标只在 `icon=quote` 时输出 → 移到 `endcase` 之后。
3. 渲染器里手写了 `{%%-`（本意 `{%-`），会原样输出到页面 → 已改。

**线上实测（2026-12-20）**：
| 页面 | 改前 | 改后 | 变化 |
|---|---|---|---|
| `/collections/dressers` | 3,148,245 | 2,900,315 | **−247,930（−7.9%）** |
| 首页 `/` | 2,463,829 | 2,379,916 | **−83,913（−3.4%）** |

- 集合页 svg 字符 656,695 → 409,264；`<symbol>` 各 1 个、`<use>` 星标 128 / 箭头 128 / 定位针 62 / 勾选 60 / 标尺 61 / 眼睛 60，星标与箭头 path 在页面里各只剩 1 处（即 symbol 内），无 Liquid error。
- 浏览器视觉核对：集合页商品卡片星标正常呈金色（4.75 显示 4 满 1 半），卡片悬浮的 quickview / compare / ruler 三个图标正常，PDP 与 footer 无缺图。
- 本地备份与改写稿：`dist\rw-icon-sprite.liquid`、`dist\icon_all_before_sprite.liquid` / `_after_sprite.liquid`、`dist\icon_review_before_sprite.liquid` / `_after_sprite.liquid`、`dist\theme_layout_before_sprite.liquid`；脚本 `scripts\build_sprite.py`（`--apply` 上传）、`scripts\verify_sprite.py`（线上核验）。

**剩余冗余**：PDP 仍有约 107 KB 重复 svg（社交图标 ×4 各 5,532 字符、主题切换太阳/月亮 6,167、社交链接 4,229），blog 与内容页各约 62 KB。再抽一轮可再省 60–80 KB/页，收益递减，暂不动。
"""
with io.open(LEDGER, "r", encoding="utf-8") as f:
    txt = f.read()
if MARK in txt:
    print("already present, skip")
else:
    with io.open(LEDGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    print("appended; new size", os.path.getsize(LEDGER))
