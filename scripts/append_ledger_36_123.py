# -*- coding: utf-8 -*-
"""台账追加 §36.123：PDP 图片裁切修复的全站覆盖核实 + 两处表层计数修正 + 巡检新增断言。"""
import io
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(os.path.dirname(ROOT), "REEWII-外链台账-2026-12-17.md")

TEXT = u"""
### 36.123 PDP 描述区图片裁切：全站覆盖核实（2026-12-25）

**判定**：全站 45,208 个商品，`templateSuffix` 全部为空 → 100% 走 `templates/product.json`，也就是唯一挂了
`pdp-description` + `pdp-scenarios` 两个 section 的模板。修复是主题级 CSS（`.pdpd-media img { width:100%;
height:auto; object-fit:contain }`，`.pdpd-media` 去掉 `aspect-ratio:16/10`），改一处全站生效。

**模板盘点**：主题里另有 8 个非默认商品模板 —— bedding / bedroom-furniture / clock / garden-pot /
kid-bed / kid-room-decor / lighting / sofa，它们的 section 顺序是 `main-product > product-details > ...`，
**不含 pdpd 两个 section**；当前 0 个商品使用它们（45,208 全在默认模板）。若以后启用这些模板，
描述区走 `product-details` 的 `.rte` + `truncate-text`（折行截断），图片不再是 pdpd 那套 CSS，需重新核对。

**抽样核验**（直连、清空代理）：
- sitemap 均匀抽样 300 页：298 PASS；1 个读超时（versatile-storage-cabinets-...-outdoor-gril）、1 个 404（laurel-outdoor-4-seater-chat-set，已下线但仍在 sitemap）。
- 集合抽样 82 页（bedding / lighting / kids / bedroom-furniture / clocks / all）：81 PASS，同 1 个超时。
- 判定口径：页内存在 `.pdpd-media img` 且 `object-fit:contain` + `height:auto`，且 `.pdpd-media` 无 `aspect-ratio`。
- 描述区图片 src 取 `product.images`（1400px 宽），1:1 与 3:2 图在 contain 下均完整，无上下/左右裁切。

**顺带修两处表层计数（正文对、页脚/分类区在骗 AI）**：
1. `layout/theme.liquid`：`All 24 sizing tables` → `All 25 sizing tables`（服务端 `?cb=77` 复验通过；浏览器看旧值属本地缓存）。
2. `snippets/rw-sizing-links.liquid`：`All 7 datasets, with CSV and JSON` → `All 25 sizing tables, with CSV and JSON`
   （分类页"该品类尺寸数据"区块的链接文案，停在 7 表时代）。
   脚本：`scripts/fix_sizing_links_count.py`（先备份 `theme_snapshot/pdp/_original__snippets__rw-sizing-links.liquid`，upsert 后回读比对）。

**巡检加固**（`scripts/check_version_consistency.py`）新增第 7、8 条断言：
- 第 7 条 `count_label_issues()`：页面里任何 `All N sizing tables` / `All N datasets` 的 N 必须等于真值表数（28 页全扫，页脚文案在每页都出现）。
- 第 8 条 `pdp_issues()`：从 sitemap 抽 3 个商品页，断言 `.pdpd-media` 无 `aspect-ratio`、`.pdpd-media img` 为 `contain` + `height:auto`；报告里单列 `pdp_images` 段。
- 复跑结果：28/28 PASS，PDP 3/3 PASS，退出码 0。报告 `dist/version_consistency.json`。

**覆盖报告**：`dist/pdp_template_distribution.json`（45,208 / 全默认模板）、`dist/pdp_image_full_sweep2.json`（300 抽样）、
`dist/pdp_image_full_sweep.json`（集合抽样 82 页）。
"""

with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TEXT.replace("\n", "\r\n"))
print("ledger ->", LEDGER, os.path.getsize(LEDGER), "bytes")
