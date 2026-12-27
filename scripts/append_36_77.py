# -*- coding: utf-8 -*-
import io

LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARKER = "<!-- §36.77 -->"

BLOCK = MARKER + """

## §36.77 答案块第四批（5 个，收口剩余表）+ GA4「AI Assistant」渠道组口径

**一、答案块 54 → 59**

第三批（§36.76）后仍未被任何答案块引用的表：dresser-clearance、laundry-clearance、crib-clearance、doorway-stair-clearance、furniture-clearances、nightstand-height、closet-aisle、coffee-table-room。本轮把前五张落到对应集合：

| 集合 | 库存 | 取材表（行数） | 块内数字 | 数据页 |
| --- | --- | --- | --- | --- |
| bedroom-storage | 1,942 | dresser-clearance（8） | 双屉柜 48×19，抽屉抽 22，前置 30 走道，房深 71；高五斗侧距 24 | /pages/dresser-clearance |
| bath-and-laundry | 576 | laundry-clearance（13） | 洗烘并排需 58 宽 × 66 深（后 6 走管、前 30 门扇）；单机 32×66；叠放宽减半 32 | /pages/laundry-clearance |
| kids-furniture | 174 | crib-clearance（13） | 婴儿床 28×52，贴墙安全；2–9 为夹困带，<2 或 >9 才算安全；开放侧 36 走道 | /pages/crib-clearance |
| modern-entryway-furniture | 50 | doorway-stair-clearance（12） | 三人沙发侧抬需 36 过 30 门不可行；双人沙发 34，过 36 门余 2 | /pages/doorway-stair-clearance |
| benches | 205 | furniture-clearances（23） | 通行侧留 36；27–80 高空挂物出挑 ≤4；座位旁留 30×48 地面 | /pages/furniture-clearance-dimensions |

词数 41–51，`metafieldsSet` 写 10 条 `userErrors: []`，线上 5/5 命中块与 note。盘点复跑：**59 / 1,008**。

未被引用的表剩 3 张：nightstand-height、closet-aisle、coffee-table-room（对应集合 nightstands / coffee-tables 已有块，closet 类目站内不存在独立集合，故不强塞）。

**二、GA4 现在有「AI Assistant」独立渠道组（GEO 口径升级）**

用户提供的 GA4 截图（报表：业务目标 › 发掘潜在客户 › 流量获取情况，过去 28 天 2026-11-22~12-19，来源/媒介含 chatgpt）：

- 默认渠道组里**已出现 `AI Assistant` 这一独立渠道**，与「总计」虚线日曲线并行（绿线约 50–80/日）
- 筛选 `chatgpt` 后的小计：**3,203 会话**、感兴趣会话 2,938（91.73%）、平均互动时长 31 秒、事件 26,105（每会话 8.15）；行级：`chatgpt.com / feed` 1,851（57.79%）、`AI Assistant / chatgpt.com / ai-assistant` 1,362（42.52%）；表内 `1-2/2`，即还有第二页来源未取

口径影响（重要）：此前 AI 渠道是靠 `来源/媒介` 手筛（knows chatgpt only），现在 GA4 自带渠道组 `AI Assistant`，可直接把 Gemini / Perplexity / Copilot / Grok 一并纳入同一口径，且能给出互动质量（91.7% 感兴趣会话、31 秒）——这是评估 GEO 效果比会话数更有说服力的指标。

**待取**：该筛选表的第 2 页来源明细（判断除 chatgpt 外是否已有 gemini / perplexity / copilot / grok 会话）。取到后并入 `reewii-ga4-ai-referrer-*`，作为 GEO 的基线口径。

**表格侧**：`reewii-aeo-baseline-log.csv` 仍未恢复，Grok 十行待写。

"""

with io.open(LEDGER, "r", encoding="utf-8") as f:
    before = f.read()
if MARKER in before:
    print("SKIP")
else:
    with io.open(LEDGER, "a", encoding="utf-8") as f:
        f.write(BLOCK)
    with io.open(LEDGER, "r", encoding="utf-8") as f:
        after = f.read()
    print("OK before=%d after=%d" % (len(before), len(after)))
