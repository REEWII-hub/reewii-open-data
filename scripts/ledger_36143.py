# -*- utf-8 -*-
"""Append section 36.143 to the ReeWii ledger."""
import io

TEXT = """
## §36.143 2026-12-26（晚）集合层内容与元数据收口 + 四个方法论修正

### 1. 集合 FAQ 去重（第五批 6 个，累计 55）
`scripts/rewrite_coll_faq_batch5.py`：shop-living-room(2678)、furniture-sets(173)、living-room-cozy(76)、big-sale(5411)、on-sale-now(5410)、sale(5202)，各 6 问，`metafieldsSet` `userErrors []`。
关键发现：全站 1,008 个集合里，**仍与其他集合共用同一份 FAQ 的只剩 38 个**（判据 `custom.faq_json` 完全相同的集合数 ≥4），其余 970 个已各自不同。之前「88 组、最大一组 111 个集合共用」是重写前状态，不能当现状引用。
线上复核（Firecrawl v2 `rawHtml` + 缓存破坏参数）：shop-living-room、big-sale 均 FAQPage 1 / `"Question"` 6 / CollectionPage 1 / BreadcrumbList 1 / `<h1>` 1。

### 2. 集合 SEO 标题与描述：从 14 组重复到 1,008 全唯一
- 修复前：标题 1,008 唯一、描述 14 组重复（最差 2）；描述 45 条 >160 字符（营销文案，保留）。
- `dedupe_coll_meta_28.py` + `restore_coll_seo_titles.py`：28 个描述重复集合改写为带数字的类目专属文案（如 platform-beds-king「76 by 80 in mattress needs 140 by 119 in of room」）。
- `apply_coll_meta_safe.py`：103 条仍走模板的通用描述（"…collection at ReeWii" / "collection designed to bring lasting function"）中，句尾完整的 80 条换成「标题 — answer_block 首个事实句 + Free US shipping, 30-day returns」；23 条截断在半句处，判定不合格，保持原文。
- `fix_coll_desc_wrong_subject.py`：49 个集合的 meta 描述主语是错的父类目（christmas-trees-and-toppers → "mattress accessories"、photobooth-props-backdrop → "shoe storage"、bar-stools-and-counter-stools → "tools and hardware"）。统一改为「标题 — N pieces at ReeWii. Free US shipping on every order, 30-day returns.」，N 取 productsCount。
- 复核：`audit_coll_seo_fields.py` → 标题 1,008/1,008 唯一、描述 1,008/1,008 唯一、缺失 0、>160 的 45 条为优质长文案；`audit_coll_desc_subject.py` → 主语错配 0。

### 3. 商品层抽检（三项都健康）
- `audit_pdp_seo_fields.py`（400 个商品）：seo title/description 缺失 0、超 60/160 字符 0、描述 400/400 全唯一；标题 367 唯一、27 组重复（最差 4 个同题，均为同类棚屋变体），暂不改。
- `audit_pdp_img_alt.py`（400 个商品 / 2,186 张图）：alt 覆盖 100%，0 个商品缺图 alt。
- `audit_pdp_desc_len.py`（400 个商品）：正文最少 85 词、中位 272 词、<120 词仅 5 个（1%）→ 商品页不属于薄内容，无需批量重写。

### 4. 空集合排查（结论：无需处理）
`audit_coll_product_counts.py`：1,008 个集合，0 个空集合，1–3 个商品的仅 7 个；集合内商品数合计 252,389。最大：furniture 10,901、bedroom-furniture 9,512、lighting 8,627、big-sale 5,411。

### 5. 四个方法论修正
1. **Firecrawl 必须 v2 + `formats:["rawHtml"]`**：`POST https://api.firecrawl.dev/v2/scrape`（v1 已 410 Gone）。`rawHtml` 保留 JSON-LD，`html`/`markdown` 会剥掉 schema。Firecrawl 走 `127.0.0.1:7890` 代理；storefront 直连与代理都 429，别再用直连硬试。
2. **Shopify 集合页 HTML 有 CDN 缓存**：`/collections/living-room` 补丁生效后仍读到 0 个 `<h1>`，加 `?cb=<ts>` 后立刻 1 个 `<h1>`、`rw-chero` 28 处。「改了线上没变」的结论必须带缓存破坏参数复验。
3. **`collectionUpdate` 整体替换 `seo` 对象**：只传 `seo.description` 会清空 `seo.title`（本轮 28 个被清空，已 `restore_coll_seo_titles.py` 重建并复核 0 缺失）。改集合 seo 必须 title + description 一起传。
4. **`Collection.productsCount` 可用**，返回 `Count` 类型，必须写 `productsCount { count }`；早前「Collection 无 productCount」作废。

### 6. 本轮否决/未做
- 不改 45 条 161–167 字符的集合描述：只超 1–7 字符，文案质量高于自动生成版。
- 不批量重写商品 SEO 标题的 27 组重复：同组是真实同款不同配置（棚屋带窗/带地基），误改风险高于收益。
- 不自动清理 13 个标题带 " (2)" 的集合：每个都对得上同名兄弟集合（bathroom-storage 与 bath-and-laundry-bathroom-storage），去重会动商品归属，需人工确认。
- 根路径 XML sitemap 不可行：`templates/sitemap-recent.xml.liquid` 与 `templates/rw-fresh.xml.liquid` 上传成功、回读一致，但 `/sitemap-recent.xml`、`/rw-fresh.xml` 均 404（Shopify 只根路径映射 robots.txt / llms.txt 这类 txt）。两文件已 `themeFilesDelete` 删除。
"""

with io.open(r"C:\Users\Administrator\Doubao\chats\2026-12-15\new-chat\REEWII-外链台账-2026-12-17.md", "a", encoding="utf-8") as f:
    f.write(TEXT)
print("appended", len(TEXT))
