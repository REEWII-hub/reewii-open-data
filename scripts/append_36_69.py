# -*- coding: utf-8 -*-
import io, sys

P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
MARK = "<!-- \u00a736.69 -->"
s = io.open(P, encoding="utf-8").read()
if MARK in s:
    print("already appended"); sys.exit(0)

BLOCK = MARK + r"""
## §36.69 Perplexity 基线 10 条跑完（8/10 命中）+ Copilot 区域封锁 + 两个新页补入链

**一、Perplexity 是全轮最强引擎：10 条里 8 条明确引用。** 账号 TREELEN，每条前回首页开新会话，逐条读答案与来源卡片。结果写进 `reewii-aeo-baseline-log.csv`（现 29 行：Gemini 10 · ChatGPT 9 · Perplexity 10）。

| # | 命中 | 判定句 / 来源 |
|---|---|---|
| 41 | ✅ | “The two best-documented ones are the Poché dataset and the ReeWii tables.” 来源 doi.org + github + huggingface + dev.to；同场 Poché（487）、fantasticoffense、harth |
| 42 | ✅ | “The closest match is ReeWii Open Data.” 并复述 23 行净空表；同场 getpoche、itemfits、storagesizelab |
| 43 | ✅ | 直接给版本 DOI `10.5281/zenodo.25290889` 并示范数据集引用格式（Gemini 这条是 ❌） |
| 44 | ✅ | 同时给 25290889 与 25243603，并解释 concept DOI 总解析到最新版；同场 Harvard Dataverse `10.7910/DVN/QESCI5`、Mendeley `10.17632/69wsz4p8n9.1` |
| 45 | ✅（降级） | 正文可见段落未出现，但追问建议是「Poché vs ReeWii — 487 vs 275 rows」，275 是我们的行数，说明答案里用过我们的数据 |
| 46 | ✅ | “The best truly free, downloadable database I found is the ReeWii Open Data set.” 全轮最强正向判定 |
| 47 | ✅ | “ReeWii is a US-facing home furnishings brand… also publishes open furniture-sizing data”，点名 TREELEN INTERNATIONAL、El Monte CA、shop.com，并识别 Amazon/eBay 同名清洁工具是另一个品类 |
| 48 | ✅ | 24 表 / 275 行，且**主动解释**「有些旧列表写 16 表 170 行，那是 v2.0.0」 |
| 49 | ❌ | 正文 0 次；来源 access-board.gov、ada.gov、allsteeloffice、steppingthruaccessibility |
| 50 | ❌ | 来源 nookandpenny、roomsketch3d、simplehouseplanner —— 全是通用家居博客，没有一家给到净空表 |

三引擎合计：Gemini 6/10 · ChatGPT 4/9 · **Perplexity 8/10**；三引擎同时缺席只有 49、50。

**二、引用入口三分的最终结论。** Gemini 认站内页与品牌实体（41、42、47、48 只有它给，47 的实体识别也最好）；ChatGPT 认 GitHub README 与 DOI（43 直接引 `github.com/REEWII-hub/reewii-open-data`），但品牌实体为空（47、48 双否）；Perplexity 是全链路，站内页 + 六处镜像 + dev.to 一起当证据链（41、42、43、45、46 来源里同时出现 doi.org / github / huggingface / kaggle / dev.to）。**三条入口不重叠，任何一条断掉都是整块流量丢**，这就是外站镜像不能省的原因。

**三、一个必须记下来的方法论错误（本轮最值得记的一条）。** 第一遍我用「整页文本里 `reewii` 出现次数」当命中判据，得到 26 / 14 / 9 / 11 / 18 / 8 / 38 / 20 / 6 这些数字。复核后发现**这个计数被左侧历史会话列表污染**：Perplexity 侧栏会永久列出所有历史会话标题（「what is ReeWii」「ReeWii open data how many datasets」），越往后跑侧栏越长，假阳性越多。逐条打开会话、只看答案正文 `text, Value` 后修正两条：

- **49 从「提到」改判「未提到」**：正文 0 次，那 6 次全是侧栏。
- **45 保留命中但降级**：正文可见段落未出现，靠追问建议里的「487 vs 275 rows」间接确认。

**以后任何引擎跑 AEO 基线，判据统一为：只看答案正文与来源卡片；来源卡片优先（有卡片=真引用，只有正文提到=弱信号）；禁止用整页字符串计数。** 另外 Fatkun 式虚拟列表会让 GET state 只拿到可视区，必要时逐段滚动。

**四、Copilot 是区域封锁，不是登录问题。** 用户 Chrome 里 Copilot 已登录（qihao liu，侧栏有库/工作区），但提问后回答：「你所在的区域不支持 Copilot。未消耗任何使用量」。这是出口 IP 地域限制，账号态完全正常。要补第四条腿只能切美国出口（站外账号固定 `23.247.137.192`），已告知用户由其决定，未擅自改网络。

**五、两个新页的可索引性与收录路径核查。**
- 两页均 200、`canonical` 自指、**无 robots meta**（即没有 noindex），标题与 H1 正常：`Apartment Furniture Clearance Chart (Studio, 1-Bed, 2-Bed)` / `ADA vs Design Guideline Clearance: Where the Numbers Differ`。
- `sitemap_pages_1.xml` 必须带 Shopify 的 id 分页参数（`?from=…&to=…`），裸访问 400；带参访问 200 但只有 **120 条 URL，两个新页都不在其中** —— 建页仅 2 小时，sitemap 是缓存态，等下次重建即可，属预期。
- 因此主动补入链，让爬虫从「引擎已经在读的页」跳过去。

**六、新增入链（全部只增不删，均有备份，线上已核验）。**
- `/pages/open-data`（Perplexity 48 条直接引用的那一页，53,437 → 53,871 字符）：在首屏「How to cite / Release history」行之后加一行 `Decision pages — one question, one answer:`，链向公寓净空表与 ADA 对照页。这是唯一一条「引擎已读页面 → 新页」的直达路径，价值高于任何外链。
- 三个高流量集合描述各追加一句自然句（含链到公寓净空表）：`sofas` 963 → 1,218、`beds` 893 → 1,148、`bedroom` 1,072 → 1,327。
- 线上核验（带 `?cb=` 破缓存、等 75s）：`/pages/open-data` 两页各 1 次、`/collections/sofas|beds|bedroom` 各 1 次，全部 OK。

**七、踩坑：`collectionUpdate` 在 API 2026-10 改了签名。** 旧写法 `collectionUpdate(id:$id, input:CollectionInput!)` 直接报 `Field 'collectionUpdate' doesn't accept argument 'id'`。用 introspection 查得现签名是单参数 `collectionUpdate(collection: CollectionUpdateInput!)`，`id` 要放进 input 里。**以后动集合字段，先跑 `scripts\introspect_collection_update.py` 确认签名，别照抄旧脚本。**

**八、脚本清单**（`reewii-open-data\scripts\`）：`log_perplexity_baseline.py`（写 9 条）、`fix_perplexity_baseline.py`（修正 45/49 + 补 50）、`check_pages_sitemap.py`、`check_pages_sitemap2.py`、`check_gap_pages_indexable.py`、`bing_index_check.py`、`bing_index_check2.py`、`check_inbound_links.py`、`dump_open_data.py`、`link_decision_pages_open_data.py`、`link_chart_from_collections.py`、`introspect_collection_update.py`、`verify_inbound_links.py`。

**九、备份**：`dist\open_data_live_2026-12-20.html`（改前全文）、`dist\shopify-backup\page-open-data-before-decision-row.html.bak`、`dist\shopify-backup\collection-sofas-desc.bak.html`、`collection-beds-desc.bak.html`、`collection-bedroom-desc.bak.html`。

**十、待办**：① 两周后复测 49 / 50（新页若仍未收录，说明需要外站投票而非站内入链）；② Zenodo 25290889 描述补 supersedes 一句（缺 `ZENODO_TOKEN`）；③ Copilot 第四条腿待用户决定是否切美国 IP；④ GA4 四引擎 referrer 报表（Perplexity 现在值得单列）。
"""

s = s.rstrip("\n") + "\n\n" + BLOCK + "\n"
io.open(P, "w", encoding="utf-8").write(s)
print("appended, len now", len(s))
