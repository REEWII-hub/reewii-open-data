# -*- utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.130 2026-12-26 风格页 FAQ 补齐到 5 问 + 集合页全量盘点 + 头部 10 个集合换掉通用问答池

**一、风格页 4 问 → 5 问（对齐「FAQ 5–7 条」规范）**
`scripts/extend_style_faq_to5.py`：14 种风格各补 1 问，角度全部避开已有 4 问（boho→怎么不显乱、glam→小户型能不能做、rustic→怎么不像山屋、modern→怎么打光不像办公室、japandi→木色用几种、traditional→要不要成套、industrial→什么灯合适、minimalist→东西往哪放、farmhouse→怎么不像样板间、contemporary→曲线怎么不两年就过时、scandinavian→白到什么程度、french-country→不要雕花怎么做、shabby-chic→怎么不像坏掉、mid-century→胡桃木和柚木能不能混）。备份 `data/style_faq_4q_backup.json`；元字段 2 批写回，userErrors 空；`verify_style_faq_batch.py` → 14/14 PASS（可见 5 = schema 5）。

**二、集合页全量盘点（`scripts/audit_collections_schema.py` + `retry_collection_audit.py`）**
- 集合总数 **1008**（Admin API 全量翻页）；抽样抓取 + 降并发重试后 **1007 页成功、1 页失败**。
- CollectionPage / ItemList / BreadcrumbList / FAQPage **四项 1007/1007 全有**，没有空集合（products=0 为 0 个）。
- 每页 FAQ 恒为 5 条 —— 但**内容是通用问答池随机抽的**：`sample_collection_faq.py` 抽 24 个集合得到 24 种不同组合，且出现明显错配（outdoor 集合被问 "Which models here offer integrated lighting?"、cabinets 集合被问 "Is removable or washable covers available in this range?"）。结构合格、语义不合格，这是 AI 引用时最容易被判「内容拼凑」的形态。
- 生成逻辑确认：`snippets/rw-collection-faq.liquid` 读 `collection.metafields.custom.faq_json` 同源输出可见问答 + FAQPage，所以**改数据即可，不需要动主题**。

**三、头部 10 个集合换成类目定制问答（`scripts/fix_top_collection_faq.py`）**
按产品数取头部，按类目分 6 套内容（家具 / 卧室家具 / 灯 / 装饰 / 卧室 / 餐厨），同组集合复用：
furniture(10857)、bedroom-furniture(9499)、lighting(8623)、shop-lighting(4251)、home-decor-shop(4883)、decor-1(4518)、home-decor(3545)、bedroom(4589)、shop-bedroom(3109)、dining-kitchen(3131)。
每套 5 问全部是可核算的数字 + 数据页内链（门洞/走道、床垫与床架、床头柜高度、吊灯 30–36 in、灯罩 40–46 in、每位 24 in 桌沿、凳高 vs 台面、地毯外扩 24 in），并写明发货地 El Monte CA、全美免运费无门槛、1–3 天处理 + 3–7 天运输、大件预约配送、30 天退换。
`metafieldsSet` 1 批 userErrors 空；`verify_top_collection_faq.py` → **10/10 PASS**（首问匹配、5 条一致）。

**四、当日巡检**：站内 28/28 PASS、PDP 3/3 PASS、站外 9/10（仅 Kaggle 账号归属老问题）、GEO entry PASS。

**待办**：其余 997 个集合仍是通用问答池；建议按类目关键词分批替换（预算约 12–15 个内容组可覆盖大部分）。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
