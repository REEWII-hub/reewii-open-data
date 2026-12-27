# -*- utf-8 -*-
import io
P = r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md"
TXT = """
## §36.144 · 2026-12-27 文章层与集合层收口（全部线上生效）

### 1. 文章 summary 100% 覆盖（604/604）
- `fill_article_summaries.py` 补齐最后 72 篇（首段太短的那批）：改用「句子累加到 120–155 字符、超长在逗号/词界截断并收 `…`、结尾剔除悬空连接词」的策略，72/72 写回。
- 复核：`no summary 0`。Shopify 用 summary 生成 meta description，现在 604 篇文章都有 108–155 字符的描述来源。
- `fix_article_summary_heading.py` 只针对「summary 含 HTML 标签」这一类（4 篇 `<p>…` 开头的），改为取第一个 `<p>` 段落重推；`heading`/`too long` 两类判定放弃——前者正常散文也命中有冒号，后者是手写文案，替换是平级降质。

### 2. 文章 FAQ 双份渲染清零（64 篇）
- 审计 `audit_article_faq_double.py`：37 篇正文有内联 FAQ 段**且**有 `custom.faq_json`（页面上「Frequently asked questions」出现两次），27 篇只有内联段（无 FAQPage schema）。
- `strip_article_inline_faq.py`：把正文 `<h2>Frequently asked questions</h2>` 到下一个 `<h2>` 之间整段摘掉，可见问答改由 `snippets/rw-article-faq.liquid` 统一渲染；只有内联段的 27 篇先把 Q&A 解析进 `custom.faq_json`（h3=问、其后文本=答）。
- 复核：37 篇 metafield 条数 ≥ 内联条数，无内容丢失；64/64 写回，0 错误。

### 3. 正文内嵌 JSON-LD 去重（27 篇）
- 那 27 篇最新文章的正文里还各带 3 段 `<script type="application/ld+json">`（BlogPosting + BreadcrumbList + FAQPage），与主题中心输出重复。
- `strip_article_body_schema.py` 删掉正文中 `@type` 为 BlogPosting/FAQPage 的脚本（保留 `furniture-clearance-dimensions` 里的 Dataset 引文块）：27/27 写回。
- 线上复核 `sofa-coffee-table-distance`、`novelty-lamp-salt-disco-book`：**FAQPage 1、`"Question"` 6、`<h1>` 1、BlogPosting 1 段 JSON-LD**（第二次命中只是 `<article itemtype="…BlogPosting">` 微数据属性，不是重复 schema）。

### 4. 全站 `<title>` 换行修掉（主题层）
- 线上所有页面的 `<title>` 里都带 `\\n – ReeWii`（`layout/theme.liquid` 的 title 块被排版成多行，Liquid 原样输出换行）。
- `patch_title_block.py` 把这个块压成一行（逻辑一字不改：rw_seo_title 覆盖 / current_tags / 分页 / `page_title.size < 49` 才挂店铺名），`_push_theme_file.py layout/theme.liquid --apply`：21,729 → 21,528 字符，`matches local: True`。
- 线上复核文章页 title：`Novelty Lamps: Salt, Disco Ball, and Clip-On Book Lights`（结尾无换行）。

### 5. 604 篇全部有「Sizing references」块（此前只有 162 篇）
- `add_article_data_refs.py` 按标题主题（复用一个 26 类主题分类器）补块：117 篇给到具体数据页 + 计算器，325 篇给 open-data 枢纽 + 房间净空图。
- 结果：`rw-sizing-refs` 604/604。文章→`/pages/` 的链接从 422 条涨到 1,100+ 量级，open-data 成为全站被引最多的目标页之一。
- 说明：先试过「互链同类文章」块，但 427 篇正文本来就有 `Related Reading`，再加一层是重复噪音，放弃。

### 6. 集合 FAQ 彻底唯一（1,008/1,008）
- 重算 `audit_faq_dup_now.py`：重写前仍有 **11 组、53 个集合**共用同一份 `faq_json`（最大一组 32 个「杂项」集合共用一份站点通用问答）。
- `rewrite_coll_faq_specific.py`：保留 3 条站点政策答复（运费/退货/开放数据），把前 3 条换成该集合自己的 `answer_block` + 房间适配规则 + 当前商品数，每个集合 5–6 条。
- **写入方式修正**：`collectionUpdate` 不接受 `id` 参数、要传 `CollectionUpdateInput`；本轮 FAQ 用 `metafieldsSet(ownerId: …)` 直接写元字段，53/53 成功。
- 复核：`dup groups 0`、`collections inside dup groups 0`——1,008 个集合的 FAQ 两两不同。
- 线上抽验：bookshelves / clearance / christmas 均 `FAQPage 1 · Question 6 · CollectionPage 1 · BreadcrumbList 1 · h1 1`。

### 7. 12 个集合补 Quick answer（含 5,411 件的 sale 枢纽）
- `fill_coll_answer_blocks.py` 为 big-sale / on-sale-now / sale / new-in / other / w5281-product / accessories-装饰 / other-everything-else / office-storage-wreath / decor-accents-cat2 / top-deals / featured-deals 写 `custom.answer_block`（只写可验证的政策与事实：免运费无门槛、30 天退货、价格/库存实时）。
- 全站缺 answer_block 的集合从 12 → 0。
- `new-in` 的 meta description 只有 45 字符，一并改成 128 字符（`fix_new_in_desc.py`，title + description 一起传，符合 §36.143 的教训）。

### 8. 商品 SEO 标题去重（进行中）
- 全站 **46,321 个商品**里 **15,140 个**共用或缺失 seo title（2,166 组重复，最大一组 42 个「Queen Bed 5-pc Set」）。
- `dedupe_product_seo_titles.py` 规则收敛到「质量优先」：候选 = 商品自身标题（去品牌后缀、60 字符词界截断、剔除悬空连接词）；撞车时优先用**首个变体的 selectedOptions 值**（颜色/尺寸）做区分，其次用 handle 里带颜色/材质/尺寸词根的片段；都拿不到可读区分项就**不动**（1,630 个留待商品层去重决策）。
- 商品全量快照缓存到 `dist/products_snapshot.json`，后续重跑不再重新翻 46k 商品。

### 9. 本轮沉淀的两个接口事实
1. **`collectionUpdate` 的正确形状**：`mutation { collectionUpdate(collection: CollectionUpdateInput!) }`，输入里带 `id`；写元字段更稳的路径是 `metafieldsSet(metafields:[{ownerId, namespace, key, type, value}])`。
2. **`CollectionUpdateInput` vs `CollectionInput`** 是两个类型，变量声明写成 `$input: CollectionInput!` 会直接 `variableMismatch` 报错，必须 `CollectionUpdateInput!`。
"""
with io.open(P, "a", encoding="utf-8") as f:
    f.write(TXT)
print("appended", len(TXT))
