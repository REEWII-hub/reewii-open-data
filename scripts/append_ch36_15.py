# -*- coding: utf-8 -*-
"""Append section 36.15 (Substack post #2, topic cluster) to the ReeWii ledger."""
import io, os

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"

ANCHOR = "③ Substack 正文是纯文本段落，`THE 24 TABLES` 等小标题是普通段落而非真 heading，若在意语义结构可在编辑器里给这几行套 Heading 样式。"

SECTION = """

### 36.15 Substack 第二篇：分主题短文，7 条 dofollow（不再复制 25 条）

同域重复同一套 25 条链接，边际权重递减得很快，所以第二篇改成「一个主题 6 条表 + 1 条总目录」的做法。

- 主题：卧室尺寸（床垫 / 床头柜 / 斗柜 / 通行 / 婴儿床 / 衣柜过道）
- 标题 `How Much Floor Space a Bedroom Really Needs`（45 字符）；副标题 `Six sizing tables that decide a bedroom layout, from ReeWii Open Data under CC BY 4.0.`
- 正文结构仍走 36.14 的三段法：纯文本 head（导语 + `SIX TABLES FOR A BEDROOM`）→ `Ctrl+K` 逐条插 7 条链接 → 纯文本 tail（`WHY THESE SIX` / `ABOUT THE PUBLISHER`，含 TREELEN 注册名与香港地址）
- **新观察**：正文短于一屏时，AX **能一次把 7 条 `hyperlink` 全暴露出来**，可以直接当自检用；36.14 那篇长文因为虚拟化只显示 2 条，必须靠线上 HTML 判定。所以短文可以边做边验，长文只能发布后验。

发布：`Continue` → `Send to everyone now` → `Publish without buttons` → `Published at 19:41`
线上：`https://reewiiin.substack.com/p/how-much-floor-space-a-bedroom-really`

| 指标 | 结果 |
| --- | --- |
| HTTP / 体积 | `200` / 107,849 B |
| `<a href="https://reewii.com...">` | **7 条，7 唯一**（bedroom-circulation / closet-aisle / crib-clearance / dresser-clearance / mattress-sizes / nightstand-height / open-data） |
| `rel="nofollow"` | **0**（整页 0 处） |
| `TREELEN INTERNATIONAL LIMITED` | 5 次 |
| `33 Mong Kok Road` | 2 次 |

**口径说明**：镜像层仍是 11 站、主口径 275 条（11 × 25）；Substack 因这篇分主题文多出 7 条，Substack 单站累计 **32 条**，全站 dofollow 合计 **282 条**。后续 Substack 再补主题文（客厅 / 餐厅 / 厨房 / 卫浴）时按同样"6 + 1"配比，避免整站重复同一套链接。
"""

def main():
    raw = open(LEDGER, encoding="utf-8").read()
    assert ANCHOR in raw, "anchor not found"
    assert "36.15" not in raw, "section 36.15 already exists"
    new = raw.rstrip("\n") + SECTION.rstrip("\n") + "\n"
    with io.open(LEDGER, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print("ok bytes=", os.path.getsize(LEDGER))

if __name__ == "__main__":
    main()
