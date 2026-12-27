# -*- coding: utf-8 -*-
"""台账追加 §36.124：PDP 场景卡片从"点不动"改成可点 + 撑满 + 手机横滑。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(os.path.dirname(ROOT), "REEWII-外链台账-2026-12-17.md")

TEXT = u"""
### 36.124 「Where this piece works best」场景卡片：从点不动到可点（2026-12-25）

**问题**（用户截图）：三张场景卡挤在左边，右侧一大片空白；鼠标点上去没任何反应。
**根因**（`sections/pdp-scenarios.liquid`）：
1. 卡片是 `<article class="pdp-scn__card">`，**没有 href**，整块不可点、无 hover、无 CTA；
2. 网格 `grid-template-columns: repeat(auto-fit, minmax(230px, 262px))` 把卡片最大宽度锁在 262px，
   4 张卡只有 ~1,100px，宽屏右侧自然空一大块，看起来像没加载完；
3. 手机端是直接换行堆叠，没有横向滑动，卡片被压到很窄。

**改法**（`scripts/fix_pdp_scenarios_clickable.py`，备份 `theme_snapshot/pdp/_original__sections__pdp-scenarios.liquid`，
`themeFilesUpsert` 后回读比对，`readback ok: True`）：
1. 卡片 `<article>` → `<a class="pdp-scn__card" href="{{ scn_url }}">`，加 `aria-label`；
2. 场景 → 集合映射：living-room / bedroom / dining-and-kitchen / home-office / outdoor / small-spaces /
   storage / entryway；解析顺序 `collections[handle]`（且 products_count>0）→ 商品自己的第一个集合 →
   `routes.all_products_collection_url`，保证链接永远不空（small-spaces 目前没有对应集合，走第二级兜底）；
3. 卡片底部加 CTA `Shop {{ 集合名 }} →`，hover 抬升 2px + 阴影 + 边框变色，键盘 `:focus-visible` 有焦点环；
4. 桌面网格 `minmax(230px, 1fr)` 撑满整行，不再留空白；
5. 手机（≤767px）改成横滑带：`display:flex; overflow-x:auto; scroll-snap-type:x mandatory`，
   卡片 `flex:0 0 78%`，右侧露出半张提示可滑，隐藏滚动条。

**全站覆盖**：这是 `templates/product.json` 单一模板里的 section，45,208 个商品全部走该模板。
`scripts/pdp_scenario_clickable_sweep.py` 抽样 120 个商品页：**119 PASS**（有场景区的页面卡片全部是
`/collections/...` 链接、无 `<article>`、无 262px 上限、有 swipe CSS），1 个 404 是已下线的
`laurel-outdoor-4-seater-chat-set`（仍在 sitemap 里，非本次问题）。

**巡检加固**：`check_version_consistency.py` 的 `pdp_issues()` 增加第 9 条断言 —— 抽样商品页若出现
`pdp-scn__card`，必须是 `<a href="/collections/...">`、不得有 `<article>`、不得回退 `minmax(230px, 262px)`、
必须有 `scroll-snap-type: x mandatory`。复跑：28/28 PASS + PDP 抽样 3/3 PASS，退出码 0。

**注意**：主题改动即时生效，但 storefront HTML 有 CDN/本地缓存，浏览器里看不到变化先 `?v=随机` 或强刷
（本次复验就踩到：普通刷新仍是旧的 `<article>`，加参数后新样式和 CTA 才出现）。报告
`dist/pdp_scenario_clickable_sweep.json`。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT.replace("\n", "\r\n"))
print("ledger ->", LEDGER, os.path.getsize(LEDGER), "bytes")
