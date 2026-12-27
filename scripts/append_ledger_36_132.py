# -*- utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.132 2026-12-26 look 30 页 + room-tour 6 页 FAQ 补到 5 问（内容页 58 页全部达标）

**做法**
- `data/look_tour_faq_more.json`：为 30 个 look 页（客厅/卧室/餐厨/户外/办公各 6 个场景）和 6 个实景案例页各写 2 条新问答，全部是与该页主题绑定的第二层信息，不与原有 3 问重复：客厅用「地毯锚定尺寸 / 低顶怎么不显重 / 织物抗晒 / 光的走向」，卧室用「床品层数 / 收纳落点 / 床头柜 26–30 in / 黑光窗帘装法」，餐厨用「长桌地毯要 9–12 ft / 90 in 桌三只吊灯 26–30 in 间距 / 长凳 17–18 in 座高」，户外用「坐垫抗霉 / 基座 50–70 lb / 2700K 户外灯 / 火盆 3 ft 与 10 ft」，办公用「视野内只留一个物件 / 5000K CRI90 任务灯 / 站坐 30:60 / 15–18 in 侧柜」，实景页用「该布局的三个关键数字（36 in 走道 / 18 in 茶几距 / 8 x 10 ft 地毯）」这类可核算复述。
- 合并进 `data/look_tour_faq_5q.json`（36 页 × 5 问，原 3 问备份 `data/look_tour_faq_3q_backup.json`），用 `add_style_faq.py --metafields --all --data look_tour_faq_5q.json --apply` 写 `page.custom.faq_json`，4 批 userErrors 全空。
- 校验器口径修正：`verify_look_tour_faq.py` 原先读的是 3 问的 `look_tour_faq.json`，导致 36 页「可见5/schema5」却全判 FAIL；改成读 5 问文件后 **36/36 PASS**（可见条数 = FAQPage mainEntity 条数且顺序一致）。

**当时的坑**：判 FAIL 并不等于页面没改好 —— 先比对「可见 / schema / 期望」三份文本完全相同，再回头查校验器读的是哪份数据，就能避免白改一轮页面。

**累计**：内容页 58 页（style 14 + look 30 + tour 6 + hub 8）全部 5 问；集合页 1008/1008 类目问答；pages WebPage/Breadcrumb 127/127。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
