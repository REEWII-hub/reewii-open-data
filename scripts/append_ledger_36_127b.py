# -*- coding: utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
**§36.127 补充（同日）**：用户要求把锁定副本也清掉，已执行 `scripts/menu_remove_open_data.py --menu main-menu-locked --apply`。该脚本已改成通用版：`--menu <handle>` 指定菜单，目标 item 自动识别（标题 = Open Data 且 url 含 open-data），默认 dry-run，备份落 `dist/menu_<handle>_backup.json`。结果：`main-menu-locked`（Main Menu (Locked)，10 个顶级项）Furniture 子项 6 → 5，userErrors 空。全菜单复查 12 个菜单，Open Data 仅剩 `help-info` 一条（type=PAGE，指向 Page 173418971430），属正常帮助入口，保留。当前状态：main-menu Furniture=6（Storage/Chairs/Tables/Dining Furniture/Outdoor/Bed Frames）、main-menu-locked Furniture=5（少 Bed Frames，因其本身是较早快照，非本次改动所致）。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
