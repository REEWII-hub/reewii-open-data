# -*- coding: utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.127 2026-12-26 主菜单 Furniture 里删掉 "Open Data" 误挂链接

**问题**：用户在首页点 Shop All 展开 Furniture 面板，第 2 行第 2 个卡片是空白格，标签写着 "Open Data"。空白是因为这条根本不是商品集合，而是一条 HTTP 外链（没有 collection 资源，主题取不到图，只渲染出文字标签）。

**取证**（`scripts/_dump_menus.py` → `dist/menus_dump.json`）：
- `main-menu`（live、default、10 个顶级项）→ Furniture 子项 7 条：Storage / Chairs / Tables / Dining Furniture / Outdoor / **Open Data（type=HTTP, url=/pages/open-data）** / Bed Frames。其余 6 条都是 COLLECTION。
- 同一条还残留在 `main-menu-locked`（Main Menu 的锁定副本，非 live）。
- `help-info` 菜单里另有一条 Open Data（type=PAGE），指向 Page 173418971430——这条位置合理，保留。

**处理**（`scripts/menu_remove_open_data.py`，默认 dry-run，`--apply` 真写）：
- 先把整棵菜单树（3 层）完整读出来落盘 `dist/menu_main_menu_backup.json`（回滚用）。
- `menuUpdate` 要求整棵 items 树重放，脚本按 id/title/type/url/resourceId/tags/items 逐层重建，只摘掉目标 item，其余字段原样回写。
- 写入结果：userErrors 空；Furniture 子项由 7 → 6（Storage / Chairs / Tables / Dining Furniture / Outdoor / Bed Frames）；顶级项仍 10 个，其余菜单未动。

**线上复核**：直连抓首页（2.42MB），"Open Data" 只剩 3 处，全部是正当位置——① 首页 FAQ 答案里的内链、② 同一段 FAQ 的 JSON-LD 文本、③ 页脚 Help Center 栏的 Open Data 链接。商品菜单标记里已无残留（首抓一次看到的是 CDN 旧缓存，换 cache-buster 复抓即消失）。

**遗留给用户决定**：`main-menu-locked` 副本里同样那条还在，如果以后把主题切到这个菜单会复活；要不要一并清掉可一句话吩咐。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
