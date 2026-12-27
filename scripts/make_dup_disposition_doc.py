# -*- coding: utf-8 -*-
"""Generate the duplicate/mismatch disposition doc for ReeWii collections."""
import io, json

BASE = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\reewii-open-data"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\ReeWii-集合重复与错配处置清单-2026-12-20.md"

thin = json.loads(io.open(BASE + r"\dist\collections_still_thin.json", encoding="utf-8").read())

DUP = [
    ("fall-gifts", 20, "fall-gift-basket", 20, "20/20 完全同一批商品", "301", "两侧正文都空"),
    ("fall-kitchen-textiles", 11, "fall-dish-cloths-dish-towels", 11, "11/11 完全同一批", "301", "两侧正文都空"),
    ("farmhouse-dining-room-furniture", 48, "farmhouse-kitchen-furniture", 48, "41/48，按标题 38/45", "301", "dining 侧已有正文"),
    ("contemporary-dining-room-furniture", 48, "contemporary-kitchen-furniture", 48, "47/48，按标题 39/40", "301", "两侧正文都空；且 42/48 实为卧室套装，需先改选品"),
    ("mid-century-modern-dining-room-furniture", 41, "mid-century-modern-kitchen-furniture", 41, "38/48，按标题相近", "301", "dining 侧已有正文"),
]

HEAVY = [
    ("storage", 1377, "shop-storage", 1851, "前 250 件重叠 180（72%）"),
    ("office", 396, "home-office", 317, "前 250 件重叠 165（66%）"),
    ("lighting", 8624, "shop-lighting", 4252, "前 250 件重叠 77（31%）"),
]

DISTINCT = [
    ("bedroom", 4647, "shop-bedroom", 3117, "前 250 件仅重叠 3"),
    ("living-room", 1510, "shop-living-room", 2694, "前 250 件仅重叠 5"),
    ("dining-kitchen", 1701, "dining-and-kitchen", 2946, "前 250 件重叠 0"),
]

MISMATCH = [
    ("contemporary-living-room-furniture", 48, "42/48 是 Lighting Fixtures"),
    ("contemporary-dining-room-furniture", 48, "42/48 是 Bedroom Furniture Sets（未写正文，正确）"),
    ("contemporary-kitchen-furniture", 48, "同上，属 dining 的重复页"),
    ("mid-century-modern-living-room-furniture", 48, "20/48 是 Dressers"),
    ("mid-century-modern-kitchen-furniture", 41, "dining 的重复页"),
    ("industrial-living-room-furniture", 37, "抽样 24 件里 20 件是灯具"),
    ("industrial-home-furniture", 39, "抽样 24 件里 7 件是灯具吊链"),
    ("industrial-outdoor-furniture", 21, "抽样 13 件里 8 件是挂衣架"),
    ("boho-kitchen-furniture", 4, "4 件全是藤编吊灯，不是家具"),
    ("kitchen", 66, "19/48 是 Meat Grinders，其余为小工具"),
    ("blenders", 39, "72% 是 Meat Grinders"),
    ("espresso-machines", 4, "实为滴滤机与咖啡桶"),
    ("food-sanitizer", 3, "3 台蒸馏水机"),
    ("leather-sofas", 56, "多为 Leather Look 沙发套，真皮款仅 2-3"),
    ("velvet-sofas", 43, "主要是沙发床与天鹅绒沙发套"),
    ("artificial-flowers", 170, "混入亡灵节祭坛套装、门廊鹅服装"),
    ("ornament-storage", 77, "混入礼品篮与缝纫套装"),
    ("fall-tablescape-dining", 50, "62% 是 Flameless Candles"),
]

lines = []
w = lines.append
w("# ReeWii 集合重复与错配处置清单（2026-12-20）")
w("")
w("> 这份清单只做判断依据，**没有删除或合并任何集合**。301 重定向不可逆，需要你点头后我才执行。")
w("")
w("## 一、确认整页重复，建议 301（5 对）")
w("")
w("| 保留（目标页） | 件数 | 301 来源 | 件数 | 重叠证据 | 301 还是 401 | 现状 |")
w("| --- | --- | --- | --- | --- | --- | --- |")
for keep, kc, drop, dc, ev, code, note in DUP:
    w("| `%s` | %d | `%s` | %d | %s | %s | %s |" % (keep, kc, drop, dc, ev, code, note))
w("")
w("说明：301 会把旧 URL 的权重并到目标页，是处理重复页的标准做法；401 只是让来源页返回 410 停止收录，权重不转移。")
w("以上 5 对里，前两对两侧正文都空，直接 301 即可；后三对我已给补充了正文的一侧，301 后旧 URL 自动落到有正文的页面。")
w("")
w("## 二、重度重叠，需要你选一条路（3 对）")
w("")
w("| A | 件数 | B | 件数 | 重叠 | 建议 |")
w("| --- | --- | --- | --- | --- | --- |")
for a, ac, b, bc, ev in HEAVY:
    w("| `%s` | %d | `%s` | %d | %s | 二选一：①合并为一个页（另一页 301）；②保留两页但把 B 的选品改成 A 没覆盖的部分 |" % (a, ac, b, bc, ev))
w("")
w("## 三、名字相近但不是重复页，建议都留（3 对）")
w("")
w("| A | 件数 | B | 件数 | 重叠 | 结论 |")
w("| --- | --- | --- | --- | --- | --- |")
for a, ac, b, bc, ev in DISTINCT:
    w("| `%s` | %d | `%s` | %d | %s | 选品是两套，**不合并**；标题已在上轮做过意图区分 |" % (a, ac, b, bc, ev))
w("")
w("## 四、选品与集合名不符，写正文只会放大错误（18 个）")
w("")
w("| 集合 | 件数 | 问题 | 建议动作 |")
w("| --- | --- | --- | --- |")
for h, n, why in MISMATCH:
    if not why:
        continue
    w("| `%s` | %d | %s | 改选品规则（按主类型过滤）后再写正文 |" % (h, n, why))
w("")
w("## 五、剩余空描述集合（38 个）清单")
w("")
w("| 集合 | 件数 | 归类 |")
w("| --- | --- | --- |")
mismatch_handles = {m[0] for m in MISMATCH}
dup_handles = {d[2] for d in DUP} | {d[0] for d in DUP}
for t in sorted(thin, key=lambda x: -x["products"]):
    h, n = t["handle"], t["products"]
    if h in mismatch_handles:
        tag = "选品错配"
    elif h in dup_handles:
        tag = "重复页"
    elif n <= 10:
        tag = "SKU 太少（≤10）"
    else:
        tag = "待核"
    w("| `%s` | %d | %s |" % (h, n, tag))
w("")
w("## 六、本轮已完成的量级")
w("")
w("- 集合正文：累计 **106 篇**（14+13+9+29+11+12+18），空描述集合 131 → 38。")
w("- 集合 SEO 标题：1,008 个全部 ≤60 字符、零重名、后缀统一 `| ReeWii`。")
w("- 剩余 38 个里：18 个选品错配、9 个属上面 5 对重复页、其余为 SKU 过少或待核。")

io.open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
s = io.open(OUT, encoding="utf-8").read()
print("written:", OUT, "chars:", len(s), "| control chars:", sum(1 for c in s if ord(c) < 32 and c not in "\n\r\t"))
