# -*- coding: utf-8 -*-
import io
p = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
txt = io.open(p, encoding="utf-8").read()
marker = "<!-- §36.79 -->"
if marker in txt:
    print("already appended")
    raise SystemExit
body = r"""

<!-- §36.79 -->

## §36.79 PDP 尺寸进入结构化数据 + 品牌实体 sameAs 单点化（两处模板改动，均已线上验证）

**一、商品页 schema 补 width / depth / height（模板级，影响全站有尺寸的商品）**

起因：GA4 落地页报表显示 93.6% 的 AI 会话落在商品页，而 Top20 商品页的 JSON-LD 里 **0/20 有带单位的数字尺寸字段**，尺寸只以 `additionalProperty: PropertyValue("Dimensions")` 的自由文本存在，形如 `47.2"W x 15.15"D x 19.3"H`。AI 引擎回答"多宽 / 多深 / 多高"时拿不到可直接引用的数值。

改法（`snippets/rw-product-schema.liquid`）：把 `product.metafields.pdp.dims` 按 `"` 前的字母拆分，只输出**标了 W / D / H 的分量**，写成 `QuantitativeValue` + `unitCode: "INH"`：

- `"width": { "value": 47.2, "unitCode": "INH" }`
- `"depth": { "value": 15.15, "unitCode": "INH" }`
- `"height": { "value": 19.3, "unitCode": "INH" }`

**边界（重要）**：标成 `L`（length）的那一维**不猜**成宽或深——家具的 length 与 width 谁是谁没有统一口径，硬映射就是编数据。L 那一维仍完整保留在 `additionalProperty` 的 Dimensions 文本里。

线上验证（3/3 通过，JSON 全部可解析）：

| 商品 | 元字段 dims 原文 | 输出 width / depth / height |
| --- | --- | --- |
| inch-narrow-behind-couch-table…（AI 落地 26 会话） | 5.9"D x 51.2"W x 29.7"H | 51.2 / 5.9 / 29.7 ✅ |
| fluted-shoe-storage-bench…（31 会话） | 47.2"W x 15.15"D x 19.3"H | 47.2 / 15.15 / 19.3 ✅ |
| gallery-picture-lights-3-pack…（31 会话） | 24"L x 1.13"W x 0.78"H | 1.13 / — / 0.78 ✅（L 未硬塞进 width） |

**顺手量到的数据缺口**（本轮不猜，只记账）：Top AI 落地 17 个商品里，`pdp.dims` 缺 5 个、`pdp.material` 缺 7 个、`pdp.weight` 与 `pdp.care` **17/17 全缺**。其中落地会话第 2 高的 spotlight picture lights（49 会话）`pdp.*` 只有一个 `color`，尺寸连描述正文里也没有数字——这类页面只能靠后续从供应商规格表补，不能从文案反推。

**二、品牌实体 sameAs 从两份变一份**

问题：Organization 的 sameAs 有约 30 条（`sections/header.liquid` 里内联拼装），首页 WebPage / author 另有 9 条硬编码，同一个品牌实体在两类节点上给出互相打架的账号清单——AI 做实体核验时这是负分。

改法：新建 `snippets/rw-sameas-sources.liquid` 作为唯一来源，`header.liquid` 与 `snippets/rw-home-schema.liquid` 都 `capture` 它再经 `rw-org-sameas` 过滤（过滤掉空项与 `https://x.com` 这类空壳根域）。同时把本轮已 HTTP 200 实测过的三条新链接并入：`https://dev.to/reewii`、`https://reewii.neocities.org`（镜像首页）、`https://data.mendeley.com/datasets/69wsz4p8n9/1`。

线上验证（首页，4 个 JSON-LD 块全部可解析）：**Organization.sameAs = 31 条，WebPage.sameAs = 31 条，author.sameAs = 31 条**，三处完全一致，且新增的 Mendeley / neocities 镜像 / dev.to 均在其中。

**三、两个改动的共同意义**

以前商品页只有一段自由文本尺寸、品牌实体有两套账号——都不影响人看，但都让 AI 在"取值"这一步要自己做判断。GEO 里能被引用的一句话，通常是**带单位、带字段名、可核对**的那一句。这两处改动都不新增任何内容，只是把站上已有的真实数据挪到 AI 能直接取的位置。

**四、下一步**

1. 12-22 品牌实体 47 题复测（关键观测点）。
2. 5 个缺 `pdp.dims` 的 Top 落地商品：等供应商规格，不猜。
3. 答案块第六批：从剩余无块的高库存集合里按 GA4 落地页权重挑，优先商品页多的类目。
4. 49/50 两条 prompt 仍是四引擎全空，等抓取周期。
"""
io.open(p, "a", encoding="utf-8").write(body)
txt2 = io.open(p, encoding="utf-8").read()
print("before=%d after=%d" % (len(txt), len(txt2)))
