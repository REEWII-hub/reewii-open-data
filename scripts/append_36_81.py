# -*- coding: utf-8 -*-
import io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
LP = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
txt = io.open(LP, encoding="utf-8").read()
if "<!-- §36.81 -->" in txt:
    print("already")
    raise SystemExit
body = r"""

<!-- §36.81 -->

## §36.81 照明类目开张：新建 lighting-placement 表 + 数据页 + 5 个块，73 → 78

**一、为什么先做照明**

§36.80 算出的 AI 流量分里，前六名有五个是照明（lighting 905、shop-lighting 828、wall-lights 639、spotlights 389、picture-display-lighting 387），合计 **3,148 会话**，占前 30 名集合的近一半。而这些页面此前一条答案块都没有，原因是 24 张家具表里没有一张管照明安装尺寸。

**二、新表 `dist/lighting-placement.csv`（12 行）**

字段：id / context / fixture / reference_surface / surface_height_in / bottom_above_surface_min-max / bottom_above_floor_min-max / spacing_center_in / offset_in / ceiling_step_in_per_ft / source_type / source_ref / source_url / last_verified。

12 行的数值与出处：

| # | 场景 | 关键数字 | 出处 |
| --- | --- | --- | --- |
| L01 | 中岛吊灯 | 距台面 30–36（36 in 台面 → 离地 66–72）；间距 26–30；距岛端 12；层高每高 1 ft 加 3 | Lowe's《Measuring for Pendant Lighting》 |
| L02 | 餐桌吊灯/枝形 | 距桌面 30 | Lowe's |
| L03 | 通用壁灯 | 中心离地 60–66 | Away From Object |
| L04 | 床边壁灯 | 离地 48–60（或床垫面以上 30–36） | This Old House |
| L05 | 镜侧壁灯 | 64–70，左右间距 28–36 | Foundry Lighting |
| L06 | 镜上单灯 | 75–80 | Foundry Lighting |
| L07 | 入户门侧 | 66–72，距门套 6–12 | This Old House |
| L08 | 走廊一列 | 60–66，间距 6–8 ft | Portfolio Lighting |
| L09 | 筒灯通用间距 | = 层高的一半（8 ft→48、9 ft→54、10 ft→60） | Philips Hue |
| L10 | 洗墙 | 距墙 18–24，沿墙 36–48 | Philips Hue |
| L11 | 橱柜上方任务灯 | 距柜面 12–18 | Philips Hue |
| L12 | 可调射灯打墙面挂画 | 退距 = 0.5774 × 天花到画心的落差（落 4.5 ft → 2.6 ft），30° 投射 | eHow |

**三、口径变了，必须说清**

此前 73 个块的 note 都写「Source: ReeWii Open Data, <table> (N rows, v2.2.0, concept DOI 10.5281/zenodo.25243603), table page …」。照明这张表**不在 Zenodo 存款的 24 张表里**，所以本批 note 改成：

「Inches unless stated, cm in brackets. Source: ReeWii lighting placement guide, 12 rows compiled from published installation guidance (Lowe's, Quoizel, Philips Hue, This Old House, Foundry Lighting, Portfolio Lighting, eHow), table page /pages/lighting-placement; verified 2026-12-20.」

数据页顶部也明写「不是 ReeWii 自测，也不属于 ReeWii Open Data 的 DOI 存款」。原因：**这台机器上没有 Zenodo token**（`scripts/publish-zenodo.mjs` 需要 `ZENODO_TOKEN`，`.env` 里没有），做不了 24→25 张表的新版本存款。等 token 到位，把这张表并入存款、note 换回 DOI 口径即可，页面和块都不用重写。

**四、5 个块（词数 47–57，全部线上验证通过）**

| 集合 | AI 分 | 角度 | 块内数字 |
| --- | --- | --- | --- |
| lighting | 905 | 中岛吊灯 | 距台面 30–36；36 台面 → 离地 66–72；间距 26–30；距岛端 12；每高 1 ft 加 3 |
| shop-lighting | 828 | 壁灯高度分场景 | 通用 60–66；床边 48–60；镜侧 64–70（间距 28–36）；镜上 75–80 |
| wall-lights | 639 | 走廊与入户 | 走廊 60–66、间距 6–8 ft；入户 66–72、距门套 6–12 |
| spotlights | 389 | 筒灯间距与洗墙 | 间距＝层高一半（48/54/60）；洗墙距墙 18–24、沿墙 36–48；柜面 12–18 |
| picture-display-lighting | 387 | 射灯打挂画 | 退距 0.58 × 落差（4.5 ft → 2.6 ft），30° |

五个块刻意选了**互不重叠的角度**：同样的表，各自回答不同的问句（挂多高 / 壁灯各房间差多少 / 走廊排布 / 筒灯间距 / 打画角度），避免近重复集合出现重复块。

**五、盘点**

线上真值复扫：78 / 1,008。`reewii-collection-answerblock-inventory.csv` 已重算。数据页 `https://reewii.com/pages/lighting-placement` 已上线（12 行表格 + 8 条来源清单 + 4 条使用说明），SEO title/description 走 `global.title_tag` / `global.description_tag` 元字段（本版 PageCreateInput 不收 `seo` 字段）。

**六、下一步**

1. 有 Zenodo token → 把 lighting-placement 并入存款（v2.3.0 数据），27 页引用口径同步改回 DOI；没有 token 就维持现在的公开指引口径。
2. 12-22 品牌实体 47 题复测（不变）。
3. 可继续照此模式开第二张「无表类目」小表：圣诞/节日装饰类（christmas-decor 296 + seasonal-and-holiday 188 + christmas 158 = 642 会话）。
"""
io.open(LP, "a", encoding="utf-8").write(body)
print("ledger %d -> %d" % (len(txt), len(io.open(LP, encoding="utf-8").read())))
