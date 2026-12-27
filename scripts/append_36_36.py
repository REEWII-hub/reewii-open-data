# -*- coding: utf-8 -*-
"""Append the related-link rebuild record to the two ReeWii docs."""
import io, os

ROOT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat"
LEDGER = os.path.join(ROOT, "REEWII-外链台账-2026-12-17.md")
MASTER = os.path.join(ROOT, "SEO-GEO-网站与外链资产总清单-2026-12-18.md")

LEDGER_SEC = """
---

## 36.36 集合互链从「全站同一块样板」改成「按页算出来的相关链接」（2026-12-20 凌晨）

### 一、先查覆盖率，问题不在覆盖而在质量

把线上那版 snippet 的逻辑照搬到 Python 里，用 1,011 个集合的真实 handle + 商品数跑了一遍：

| 每页链接数 | 集合数 |
|---|---|
| 8 条 | 863 |
| 5–6 条 | 79 |
| 4 条 | 66 |
| < 4 条 | 3 |

覆盖率没问题（0 条的一个都没有），但**863 个页面拿到的都是同一组核心类目**（furniture / bedroom / living-room / dining-room / office / outdoor / decor / lighting）。同 8 条链接在 863 个页面重复出现，属于模板噪音：既没有相关性，Google 也会当样板忽略。所以这轮不是修覆盖，是修「相关性」。

### 二、改成离线算图 + metafield 驱动

- 用真实数据建图：房间词表（bedroom / living / dining / kitchen / bathroom / office / outdoor / entryway / storage / decor）、风格前缀剥离、token 重叠、父子前缀关系、同房间父级（每个房间取商品数最大的非风格集合，例如 bedroom → bedroom-furniture、dining → dining-and-kitchen、living → shop-living-room）。
- 打分规则落到可解释的几条：同房间 +3、父子前缀 +4、token 重叠每项 +3（上限 2 项）、同风格 +3、风格与非风格混合 −4、宽泛集合 −2、父级 +4、材质/颜色/尺寸变体 −6（`coffee-tables-mdf`、`sideboards-and-buffets-white` 这类不再抢位）。
- 三条防噪音规则：① 变体集合（只在原 handle 后加材质/尺寸词）直接排除；② 同一词族最多 2 个（避免 nightstands 页全挂 bed 系）；③ 同时共享 2 个以上类目词的候选最多 2 个。
- 天花板 8 条，先家族（fall/holiday）再 topical，最后用同房间兜底补到 5 条。
- 结果写进 `custom.rw_related`（single_line_text_field，逗号分隔 handle），**971 个集合写入、0 报错**。
- snippet 改成优先读 metafield，读不到时回退到原来的 handle 推导（保证任何页面都有块，不留空白）；输出端再加两道闸——跳过空 handle、跳过自己、跳过 0 商品集合。

### 三、链接数分布（写入后实测 metafield）

| 每页链接数 | 集合数 |
|---|---|
| 8 条 | 658 |
| 5–7 条 | 143 |
| 4 条 | 28 |
| 1–3 条 | 约 100（多数是 <10 件的薄集合） |
| 0 条（走 Liquid 兜底核心类目） | 40（0 商品集合） |

### 四、抽样对比（改造前 → 改造后）

- `nightstands`（1,261 件）：样板 8 条 → `bedroom-furniture, boho-nightstands, shop-bedroom, bedroom-storage, bed-frames`。
- `boho-nightstands`（78 件）：→ `bedroom-furniture, boho-bedroom-furniture, japandi-nightstands, boho-home-furniture, boho-bookcases, boho-studio-apartment-furniture, boho-wall-decor`。
- `fall-decor`（262 件）：→ 家族 8 条（under-20、20-50、fall-living-room、fall-front-door、throw-pillow-covers、dried-plants、flameless-candles、dried-flowers）。改造前第一版曾把 `lighting` 排到首位，已被家族优先规则修掉。
- `coffee-tables`（192 件）：→ `tables, dining-tables, kitchen-dining-room-tables, console-tables, bar-tables, outdoor-tables, bar-and-bistro-tables, bedside-tables`（`coffee-tables-mdf` 已被变体规则排除）。
- `japandi-home-furniture`（48 件）：→ 自家 4 个房间集合优先，再跨风格。

### 五、验收与残留

- API 侧已回读：`nightstands` / `coffee-tables` / `fall-decor` / `boho-nightstands` / `japandi-home-furniture` / `kitchen-knives` 的 `custom.rw_related` 值均正确；snippet 5,725 B、含 metafield 分支与自链接保护；theme.liquid 的互链 render 与 noindex 钩子都在。
- 8 条集合 301（含 `shop-fall-decor`→`fall-decor`）分页扫全部 44 页重定向后**全部命中**。注意：`redirects.json` 默认分页返回的不是全量，单页查会让老 301 显示成 MISSING，必须 `since_id` 翻页。
- **未完成**：① 新版 8 条卡片在浏览器里的肉眼验收；② `<meta name="robots" content="noindex,follow">` 是否真的输出到 HTML。两项都因为 CU 进入 `CU_PAUSED`（用户接管桌面）无法执行，按约定不绕过，留待恢复后补验。

### 六、脚本

`simulate_related.py`（照搬线上逻辑测覆盖率）、`build_related_graph.py`（建图 + 打分 + 写 metafield，`--apply` 生效）、`verify_round2.py`（metafield / snippet / 钩子回读）、`verify_redirects_paged.py`（301 分页核对）。
"""

MASTER_SEC = """
### 0.11 集合互链升级为按页相关链接（2026-12-20 凌晨）

- **诊断**：原互链在 1,011 个集合里覆盖 100%，但 863 个页面拿到的是同一组核心类目 → 是样板不是内链。
- **做法**：离线用真实 handle / 商品数 / 风格前缀 / 房间词建图打分（同房间、父子、token 重叠、同风格，排除材质尺寸变体与同词族堆叠），把结果写进 `custom.rw_related`，**971 个集合写入 0 报错**；snippet 改为优先读 metafield，缺失时回退原逻辑，并过滤空 handle / 自身 / 0 商品集合。
- **分布**：8 条 658 个、5–7 条 143 个、4 条 28 个、1–3 条约 100 个（多为 <10 件薄集合）、0 条 40 个（0 商品，走 Liquid 兜底）。
- **301**：8 条集合重定向分页核对全部命中（`redirects.json` 需 `since_id` 翻页，单页会假阴性）。
- **待验**：新版卡片浏览器肉眼验收、meta robots 实际输出——CU_PAUSED，未绕过。
"""


def append(path, sec, marker):
    txt = io.open(path, encoding="utf-8").read()
    if marker in txt:
        print(os.path.basename(path), "already has", marker)
        return
    if not txt.endswith("\n"):
        txt += "\n"
    io.open(path, "w", encoding="utf-8", newline="\n").write(txt + sec)
    print(os.path.basename(path), "appended", len(sec), "chars ->", os.path.getsize(path))


append(LEDGER, LEDGER_SEC, "## 36.36")
append(MASTER, MASTER_SEC, "### 0.11 集合互链升级")
