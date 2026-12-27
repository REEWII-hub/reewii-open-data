# -*- coding: utf-8 -*-
"""Append section 36.16 (Substack topic cluster: 4 more posts) to the ReeWii ledger."""
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ANCHOR = '后续 Substack 再补主题文（客厅 / 餐厅 / 厨房 / 卫浴）时按同样"6 + 1"配比，避免整站重复同一套链接。'

SECTION = """

### 36.16 Substack 主题矩阵补齐：客厅 / 餐厅 / 厨房 / 卫浴四篇，各 7 条 dofollow

按 36.15 定下的「6 表 + 1 总目录」配比，一次把剩下四个房间主题全部做完。四篇结构完全一致：纯文本 head（导语 + `SIX TABLES FOR ...`）→ `Ctrl+K` 逐条插 7 条链接 → 纯文本 tail（`WHY THESE SIX` + `ABOUT THE PUBLISHER`，含 TREELEN 注册名与香港地址 + CC BY 4.0 + DOI）。

| # | 主题 | 线上 URL | HTTP / 体积 | reewii.com dofollow | nofollow | TREELEN |
|---|---|---|---|---|---|---|
| 3 | 客厅 | `https://reewiiin.substack.com/p/living-room-dimensions-that-decide` | 200 / 107,792 B | **7**（7 唯一） | 0 | 5 次 |
| 4 | 餐厅 | `https://reewiiin.substack.com/p/dining-room-fit-table-chair-and-walkway` | 200 / 107,829 B | **7**（7 唯一） | 0 | 5 次 |
| 5 | 厨房 | `https://reewiiin.substack.com/p/kitchen-aisle-island-and-laundry` | 200 / 107,630 B | **7**（7 唯一） | 0 | 5 次 |
| 6 | 卫浴与收纳 | `https://reewiiin.substack.com/p/bathroom-and-closet-clearances-people` | 200 / 107,657 B | **7**（7 唯一） | 0 | 5 次 |

各篇链接分配（每篇 6 表 + `open-data`）：

- 客厅：sofa-sizes / coffee-table-sizes / rug-sizes / tv-size-viewing-distance / wall-art-hanging-height / bookshelf-depth-sizes
- 餐厅：dining-table-sizes / dining-chair-pullout / sideboard-depth / bar-stool-height / doorway-stair-clearance / furniture-clearance-dimensions
- 厨房：kitchen-island-aisle-width / bar-stool-height / laundry-clearance / doorway-stair-clearance / furniture-clearance-dimensions / closet-depth-sizes
- 卫浴：bathroom-vanity-clearance / closet-aisle / closet-depth-sizes / doorway-stair-clearance / dresser-clearance / curtain-rod-length

**单站累计**：Substack = 首页长文 25 条 + 卧室篇 7 条 + 四篇各 7 条 = **60 条 dofollow**（6 篇文章，0 条 nofollow）。
**全站累计**：镜像层主口径 275 条（11 站 × 25）+ Substack 主题篇 35 条 = **310 条 dofollow**。24 张表在 Substack 内已被不同文章复访 2-3 次，属于自然的内容分发密度，不建议再往上堆。

### 36.17 可复用的批量发文模板（下次直接照抄）

四篇一次跑完的关键是把「浏览器动作」和「剪贴板写入」解耦，每篇固定 5 步 5 次工具调用：

1. `scripts/gen_substack_posts.py` 一次性生成 `substack_postN_head.txt` / `substack_postN_tail.txt`（纯 ASCII 校验 + 标题字符数打印）
2. PowerShell `set_clip_file.ps1 -Path <head>` 把 head 写进剪贴板
3. `omni_device_use`：导航 `publish/post` → 解析 `edit "title"` / `edit "Add a subtitle…"` / 正文 edit 的索引 → 填标题副标题 → 点正文 → `ctrl+v` 粘 head
4. 同法循环 7 条链接（`performSecondaryAction(body,'set_focus')` → `ctrl+End` → `Return` → `ctrl+k` → 解析 `Enter text…` / `Enter URL...` / 弹窗 `Link`）
5. `set_clip_file.ps1 -Path <tail>` → 粘 tail → `Continue` → `Send to everyone now` → `Publish without buttons` → 分享页读真实 slug

**踩过的两个坑**：① 每次 `getApp` 之后如果隔了别的长任务，再输入会报 `App belongs to an earlier desktop binding`，必须重新 `getApp` 并先 `getState` 观察，别重放；② gcu 的 JS 会话跨调用持久，`const/let` 声明过的变量名第二次用会 `Identifier has already been declared`，循环变量一律换名（本轮用了 `ln3/ln4/ln5/ln6`、`p4v/p5v/p6v` 这套）。
"""

def main():
    raw = open(LEDGER, encoding="utf-8").read()
    assert ANCHOR in raw, "anchor not found"
    assert "36.16" not in raw, "section 36.16 already exists"
    new = raw.rstrip("\n") + SECTION.rstrip("\n") + "\n"
    with io.open(LEDGER, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("ok bytes=", os.path.getsize(LEDGER))

if __name__ == "__main__":
    main()
