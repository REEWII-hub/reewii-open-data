# -*- utf-8 -*-
import io, os
LEDGER = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = u"""
## §36.131 2026-12-26 集合页问答全部换成类目定制（998 个集合一次清完，1008/1008 覆盖）

**问题**：全站 1008 个集合的 FAQPage 结构齐备，但除头部 10 个外，997 个都是通用问答池随机抽的 5 条，错配明显（户外集合问内置照明、橱柜集合问可拆洗布套）。结构与语义脱节，正是 AI 引擎最会判为「拼凑内容」的形态。

**做法**（改数据不改主题：`rw-collection-faq.liquid` 由 `collection.metafields.custom.faq_json` 同源输出可见问答 + FAQPage）
1. `scripts/classify_collections.py`：按 handle 关键词把 1008 个集合归到 19 个类目桶（lighting 113 / kitchen 89 / decor 88 / seating 84 / bedroom-furn 80 / outdoor 71 / storage 58 / bedding 48 / bath 46 / tables 44 / dining 39 / general 37 / holiday 37 / party 31 / christmas 29 / fall 24 / rug-textile 16 / office 12 / kids 7），未命中仅 1 个。
2. `data/collection_faq_packs.json`：19 套类目问答，每套 5–7 条，数字全部取自已发布的 25 张表（岛台 42/48/36 in、吊灯 30–36 in、灯罩 40–46 in、每座 24 in 桌沿、凳高 24–26 / 28–30、地毯外扩 24 in、隔板进深 8–9 in、洗衣房 29×72 in、书桌 42 in 抽椅 + 36 in 过道、电视 1.2/1.6/2.5 倍对角线……），并统一带发货/时效/30 天退换口径。
3. `scripts/apply_collection_faq.py`：每页 6–7 问 = 1 条以集合标题锚定的「下单前核对」问（按类目分 4 种答案：家具量尺 / 活动量数 / 织物尺寸 / 厨具内径）+ 5 条类目问答；风格集合（glam-、japandi- 等）额外插一条风格签名问；再按关键词做前置旋转（tiki 火炬→火炬问答、电视柜/茶几→客厅组、衣帽架/柜→量开口、扩香/蜡烛→扩香问答），避免「电视柜被问几个人吃饭」。
4. 3 轮全量 `metafieldsSet`（15 个一批，共 67 批/轮），userErrors 全空，`dist/collection_faq_applied.json` 记 998 个 handle。头部 10 个集合保留先前人工拟定的 5 问不覆盖，合计 1008/1008 全有问答。

**线上校验**（storefront 直连，带 cb 绕 CDN）：`scripts/verify_collection_faq_packs.py` 两轮共 56 页，可见问答条数 == FAQPage mainEntity 条数（5/6/7 三种），首问文案与写入一致；除一次线路超时（glam-entryway-furniture，复验 PASS）外全部 PASS。抽查 tiki-torches / tv-stands / coat-racks / diffusers-and-oils-reed 等原错配页，问答主题已贴合。

**当日巡检**：站内 28/28、PDP 3/3、站外 9/10（仅 Kaggle 账号归属）、GEO entry PASS。

**剩余**：look(30)/room-tour(6) 内容页仍是 3 问（低于 5–7 规范）；21 个法律/工具类 pages 无 FAQPage。
"""
with io.open(LEDGER, "a", encoding="utf-8", newline="") as f:
    f.write(TXT)
print(os.path.getsize(LEDGER))
